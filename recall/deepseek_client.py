import requests
import json
import time
from typing import Dict, List, Optional, Any
import logging

class DeepSeekClient:
    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
        self.logger = logging.getLogger(__name__)
    
    def _make_request(self, endpoint: str, data: dict, timeout: int = 30) -> dict:
        """发送API请求"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.post(url, json=data, timeout=timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"DeepSeek API request failed: {str(e)}")
            return {'error': f'Request failed: {str(e)}'}
        except ValueError as e:
            self.logger.error(f"Invalid JSON response: {str(e)}")
            return {'error': f'Invalid JSON response: {str(e)}'}
    
    def analyze_market(self, symbol: str, market_data: dict, strategy: str = "rsi_macd") -> dict:
        """分析市场数据并给出交易建议"""
        prompt = self._build_market_analysis_prompt(symbol, market_data, strategy)
        
        data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的量化交易分析师。请基于提供的市场数据，给出专业的交易建议。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
            "max_tokens": 1000
        }
        
        return self._make_request("/chat/completions", data)
    
    def _build_market_analysis_prompt(self, symbol: str, market_data: dict, strategy: str) -> str:
        """构建市场分析提示词"""
        current_price = market_data.get('current_price', 0)
        rsi = market_data.get('rsi', 0)
        macd_signal = market_data.get('macd_signal', 0)
        macd_histogram = market_data.get('macd_histogram', 0)
        ma_short = market_data.get('ma_short', 0)
        ma_long = market_data.get('ma_long', 0)
        bb_upper = market_data.get('bb_upper', 0)
        bb_lower = market_data.get('bb_lower', 0)
        bb_middle = market_data.get('bb_middle', 0)
        volume = market_data.get('volume', 0)
        
        prompt = f"""
请分析以下{symbol}的市场数据并给出交易建议：

当前价格: ${current_price:.4f}
成交量: {volume:,.0f}

技术指标:
- RSI (14): {rsi:.2f}
- MACD信号: {macd_signal:.4f}
- MACD柱状图: {macd_histogram:.4f}
- 短期均线 (20): ${ma_short:.4f}
- 长期均线 (50): ${ma_long:.4f}
- 布林带上轨: ${bb_upper:.4f}
- 布林带中轨: ${bb_middle:.4f}
- 布林带下轨: ${bb_lower:.4f}

当前策略: {strategy}

请基于以上数据：
1. 分析当前市场趋势
2. 评估技术指标信号
3. 给出具体的交易建议（买入/卖出/持有）
4. 提供风险等级评估（1-5级）
5. 建议仓位大小（0-100%）
6. 简要说明理由

请以JSON格式返回分析结果：
{{
    "action": "buy/sell/hold",
    "confidence": 0.0-1.0,
    "risk_level": 1-5,
    "position_size": 0-100,
    "reasoning": "分析理由",
    "market_trend": "bullish/bearish/sideways",
    "key_signals": ["信号1", "信号2", "信号3"]
}}
"""
        return prompt
    
    def get_trading_decision(self, symbol: str, market_data: dict, strategy: str = "rsi_macd") -> dict:
        """获取AI交易决策"""
        try:
            response = self.analyze_market(symbol, market_data, strategy)
            
            if 'error' in response:
                return {
                    'success': False,
                    'error': response['error'],
                    'action': 'hold',
                    'confidence': 0.0
                }
            
            # 解析AI响应
            if 'choices' in response and len(response['choices']) > 0:
                content = response['choices'][0]['message']['content']
                
                # 尝试解析JSON响应
                try:
                    # 提取JSON部分
                    json_start = content.find('{')
                    json_end = content.rfind('}') + 1
                    if json_start != -1 and json_end != -1:
                        json_str = content[json_start:json_end]
                        ai_decision = json.loads(json_str)
                        
                        return {
                            'success': True,
                            'action': ai_decision.get('action', 'hold'),
                            'confidence': ai_decision.get('confidence', 0.5),
                            'risk_level': ai_decision.get('risk_level', 3),
                            'position_size': ai_decision.get('position_size', 50),
                            'reasoning': ai_decision.get('reasoning', 'AI分析'),
                            'market_trend': ai_decision.get('market_trend', 'sideways'),
                            'key_signals': ai_decision.get('key_signals', []),
                            'raw_response': content
                        }
                    else:
                        # 如果没有找到JSON，尝试从文本中提取信息
                        return self._parse_text_response(content)
                except json.JSONDecodeError:
                    return self._parse_text_response(content)
            else:
                return {
                    'success': False,
                    'error': 'No response from AI',
                    'action': 'hold',
                    'confidence': 0.0
                }
                
        except Exception as e:
            self.logger.error(f"Error getting trading decision: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'action': 'hold',
                'confidence': 0.0
            }
    
    def _parse_text_response(self, content: str) -> dict:
        """解析文本响应"""
        content_lower = content.lower()
        
        # 简单的文本解析
        action = 'hold'
        if 'buy' in content_lower or '买入' in content_lower:
            action = 'buy'
        elif 'sell' in content_lower or '卖出' in content_lower:
            action = 'sell'
        
        confidence = 0.5
        if 'high' in content_lower or '高' in content_lower:
            confidence = 0.8
        elif 'low' in content_lower or '低' in content_lower:
            confidence = 0.3
        
        return {
            'success': True,
            'action': action,
            'confidence': confidence,
            'risk_level': 3,
            'position_size': 50,
            'reasoning': content[:200] + '...' if len(content) > 200 else content,
            'market_trend': 'sideways',
            'key_signals': [],
            'raw_response': content
        }
    
    def get_market_news_analysis(self, symbol: str, news_data: List[str] = None) -> dict:
        """分析市场新闻"""
        if not news_data:
            news_data = ["暂无相关新闻"]
        
        prompt = f"""
请分析以下与{symbol}相关的新闻，并评估对价格的影响：

新闻内容:
{chr(10).join(news_data[:5])}  # 限制前5条新闻

请提供：
1. 新闻情绪分析（正面/负面/中性）
2. 对价格的影响预测
3. 建议的交易策略调整
4. 风险提示

请以JSON格式返回：
{{
    "sentiment": "positive/negative/neutral",
    "price_impact": "bullish/bearish/neutral",
    "strategy_adjustment": "建议调整",
    "risk_warning": "风险提示",
    "confidence": 0.0-1.0
}}
"""
        
        data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的金融新闻分析师，擅长分析新闻对加密货币价格的影响。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.2,
            "max_tokens": 800
        }
        
        return self._make_request("/chat/completions", data)
    
    def test_connection(self) -> dict:
        """测试API连接"""
        data = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user",
                    "content": "Hello, please respond with 'API connection successful'"
                }
            ],
            "max_tokens": 50
        }
        
        response = self._make_request("/chat/completions", data)
        if 'error' in response:
            return {'success': False, 'error': response['error']}
        else:
            return {'success': True, 'message': 'DeepSeek API connection successful'}
