import time
import json
import logging
from datetime import datetime
import numpy as np
from typing import Dict, List, Optional
from deepseek_client import DeepSeekClient

class TradingBot:
    def __init__(self, api_client, config):
        self.api_client = api_client
        self.config = config
        self.running = False
        self.logs = []
        self.performance = {
            "total_trades": 0,
            "successful_trades": 0,
            "total_pnl": 0.0,
            "win_rate": 0.0
        }
        
        # 设置日志
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # AI Agent配置
        self.use_ai = config.get('use_ai', False)
        self.deepseek_client = None
        if self.use_ai and config.get('deepseek_api_key'):
            self.deepseek_client = DeepSeekClient(config['deepseek_api_key'])
            self.log("AI Agent已启用", "INFO")
        
        # 交易参数
        self.symbol = config.get('symbol', 'BTCUSDT')
        self.strategy = config.get('strategy', 'rsi_macd')
        self.risk_per_trade = config.get('risk_per_trade', 0.02)  # 2%风险
        self.max_positions = config.get('max_positions', 1)
        self.rsi_period = config.get('rsi_period', 14)
        self.rsi_oversold = config.get('rsi_oversold', 30)
        self.rsi_overbought = config.get('rsi_overbought', 70)
        
    def log(self, message, level="INFO"):
        """记录日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "message": message
        }
        self.logs.append(log_entry)
        self.logger.info(f"[{timestamp}] {message}")
        
        # 保持最近1000条日志
        if len(self.logs) > 1000:
            self.logs = self.logs[-1000:]
    
    def get_market_data(self, symbol, limit=100):
        """获取市场数据"""
        try:
            # 这里应该调用实际的API获取K线数据
            # 为了演示，我们生成模拟数据
            data = self.generate_mock_data(limit)
            return data
        except Exception as e:
            self.log(f"获取市场数据失败: {str(e)}", "ERROR")
            return None
    
    def generate_mock_data(self, limit=100):
        """生成模拟市场数据（用于演示）"""
        np.random.seed(42)
        base_price = 50000
        prices = []
        current_price = base_price
        
        for i in range(limit):
            change = np.random.normal(0, 0.02)  # 2%标准差
            current_price *= (1 + change)
            prices.append(current_price)
        
        data = []
        for i, price in enumerate(prices):
            data.append({
                'timestamp': int(time.time() * 1000) - (limit - i) * 60000,
                'open': price * (1 + np.random.normal(0, 0.001)),
                'high': price * (1 + abs(np.random.normal(0, 0.005))),
                'low': price * (1 - abs(np.random.normal(0, 0.005))),
                'close': price,
                'volume': np.random.uniform(100, 1000)
            })
        
        return data
    
    def calculate_technical_indicators(self, data):
        """计算技术指标"""
        if not data or len(data) < 50:
            return None
        
        # 提取价格数据
        closes = np.array([float(d['close']) for d in data])
        highs = np.array([float(d['high']) for d in data])
        lows = np.array([float(d['low']) for d in data])
        
        indicators = {}
        
        # RSI
        indicators['rsi'] = self.calculate_rsi(closes, self.rsi_period)
        
        # MACD
        macd, macd_signal, macd_histogram = self.calculate_macd(closes)
        indicators['macd'] = macd
        indicators['macd_signal'] = macd_signal
        indicators['macd_histogram'] = macd_histogram
        
        # 移动平均线
        indicators['sma_20'] = self.calculate_sma(closes, 20)
        indicators['sma_50'] = self.calculate_sma(closes, 50)
        
        # 布林带
        bb_upper, bb_middle, bb_lower = self.calculate_bollinger_bands(closes, 20)
        indicators['bb_upper'] = bb_upper
        indicators['bb_middle'] = bb_middle
        indicators['bb_lower'] = bb_lower
        
        return indicators
    
    def calculate_rsi(self, prices, period=14):
        """计算RSI指标"""
        if len(prices) < period + 1:
            return np.full(len(prices), 50.0)
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gains = np.zeros_like(prices)
        avg_losses = np.zeros_like(prices)
        
        # 计算初始平均值
        avg_gains[period] = np.mean(gains[:period])
        avg_losses[period] = np.mean(losses[:period])
        
        # 计算平滑移动平均
        for i in range(period + 1, len(prices)):
            avg_gains[i] = (avg_gains[i-1] * (period - 1) + gains[i-1]) / period
            avg_losses[i] = (avg_losses[i-1] * (period - 1) + losses[i-1]) / period
        
        # 计算RSI
        rs = avg_gains / (avg_losses + 1e-10)  # 避免除零
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_macd(self, prices, fast=12, slow=26, signal=9):
        """计算MACD指标"""
        if len(prices) < slow:
            return np.zeros_like(prices), np.zeros_like(prices), np.zeros_like(prices)
        
        ema_fast = self.calculate_ema(prices, fast)
        ema_slow = self.calculate_ema(prices, slow)
        
        macd = ema_fast - ema_slow
        macd_signal = self.calculate_ema(macd, signal)
        macd_histogram = macd - macd_signal
        
        return macd, macd_signal, macd_histogram
    
    def calculate_ema(self, prices, period):
        """计算指数移动平均"""
        if len(prices) < period:
            return np.zeros_like(prices)
        
        ema = np.zeros_like(prices)
        ema[period-1] = np.mean(prices[:period])
        
        multiplier = 2 / (period + 1)
        
        for i in range(period, len(prices)):
            ema[i] = (prices[i] * multiplier) + (ema[i-1] * (1 - multiplier))
        
        return ema
    
    def calculate_sma(self, prices, period):
        """计算简单移动平均"""
        if len(prices) < period:
            return np.zeros_like(prices)
        
        sma = np.zeros_like(prices)
        for i in range(period-1, len(prices)):
            sma[i] = np.mean(prices[i-period+1:i+1])
        
        return sma
    
    def calculate_bollinger_bands(self, prices, period=20, std_dev=2):
        """计算布林带"""
        if len(prices) < period:
            return np.zeros_like(prices), np.zeros_like(prices), np.zeros_like(prices)
        
        sma = self.calculate_sma(prices, period)
        std = np.zeros_like(prices)
        
        for i in range(period-1, len(prices)):
            std[i] = np.std(prices[i-period+1:i+1])
        
        upper = sma + (std * std_dev)
        lower = sma - (std * std_dev)
        
        return upper, sma, lower
    
    def get_ai_trading_decision(self, indicators, current_price):
        """获取AI交易决策"""
        if not self.use_ai or not self.deepseek_client:
            return None
        
        try:
            # 准备市场数据
            latest = {}
            for key, values in indicators.items():
                if len(values) > 0:
                    latest[key] = values[-1]
                else:
                    latest[key] = 0
            
            market_data = {
                'current_price': current_price,
                'rsi': latest.get('rsi', 50),
                'macd_signal': latest.get('macd_signal', 0),
                'macd_histogram': latest.get('macd_histogram', 0),
                'ma_short': latest.get('sma_20', 0),
                'ma_long': latest.get('sma_50', 0),
                'bb_upper': latest.get('bb_upper', 0),
                'bb_lower': latest.get('bb_lower', 0),
                'bb_middle': latest.get('bb_middle', 0),
                'volume': 1000  # 模拟成交量
            }
            
            # 获取AI决策
            ai_decision = self.deepseek_client.get_trading_decision(
                self.symbol, market_data, self.strategy
            )
            
            if ai_decision.get('success', False):
                self.log(f"AI决策: {ai_decision['action']} (置信度: {ai_decision['confidence']:.2f})", "INFO")
                self.log(f"AI分析: {ai_decision['reasoning']}", "INFO")
                return ai_decision
            else:
                self.log(f"AI决策失败: {ai_decision.get('error', 'Unknown error')}", "WARNING")
                return None
                
        except Exception as e:
            self.log(f"AI决策错误: {str(e)}", "ERROR")
            return None
    
    def get_trading_signal(self, indicators, current_price=None):
        """获取交易信号"""
        if indicators is None:
            return "HOLD", {}
        
        # 获取最新值
        latest = {}
        for key, values in indicators.items():
            if len(values) > 0:
                latest[key] = values[-1]
            else:
                latest[key] = 0
        
        # 如果启用AI，优先使用AI决策
        if self.use_ai and current_price:
            ai_decision = self.get_ai_trading_decision(indicators, current_price)
            if ai_decision and ai_decision.get('success', False):
                action = ai_decision.get('action', 'hold').upper()
                if action in ['BUY', 'SELL', 'HOLD']:
                    return action, ai_decision
        
        # 传统技术分析策略
        signal = "HOLD"
        
        # RSI + MACD 策略
        if self.strategy == 'rsi_macd':
            # 买入信号：RSI超卖且MACD金叉
            if (latest.get('rsi', 50) < self.rsi_oversold and 
                latest.get('macd', 0) > latest.get('macd_signal', 0) and
                latest.get('macd_histogram', 0) > 0):
                signal = "BUY"
            
            # 卖出信号：RSI超买且MACD死叉
            elif (latest.get('rsi', 50) > self.rsi_overbought and 
                  latest.get('macd', 0) < latest.get('macd_signal', 0) and
                  latest.get('macd_histogram', 0) < 0):
                signal = "SELL"
        
        # 移动平均线策略
        elif self.strategy == 'sma_cross':
            sma_20 = latest.get('sma_20', 0)
            sma_50 = latest.get('sma_50', 0)
            if sma_20 > sma_50 and len(indicators['sma_20']) > 1 and len(indicators['sma_50']) > 1:
                prev_sma_20 = indicators['sma_20'][-2]
                prev_sma_50 = indicators['sma_50'][-2]
                if prev_sma_20 <= prev_sma_50:
                    signal = "BUY"
            elif sma_20 < sma_50 and len(indicators['sma_20']) > 1 and len(indicators['sma_50']) > 1:
                prev_sma_20 = indicators['sma_20'][-2]
                prev_sma_50 = indicators['sma_50'][-2]
                if prev_sma_20 >= prev_sma_50:
                    signal = "SELL"
        
        # 布林带策略
        elif self.strategy == 'bollinger':
            if current_price:
                if current_price < latest.get('bb_lower', current_price):
                    signal = "BUY"
                elif current_price > latest.get('bb_upper', current_price):
                    signal = "SELL"
        
        return signal, {}
    
    def calculate_position_size(self, account_balance, current_price):
        """计算仓位大小"""
        risk_amount = account_balance * self.risk_per_trade
        # 假设止损为2%
        stop_loss_pct = 0.02
        position_size = risk_amount / (current_price * stop_loss_pct)
        return min(position_size, account_balance * 0.1)  # 最大10%仓位
    
    def execute_trade(self, signal, current_price):
        """执行交易"""
        try:
            if signal == "BUY":
                # 获取账户余额
                account_info = self.api_client.get_account_info()
                if 'error' in account_info:
                    self.log(f"获取账户信息失败: {account_info['error']}", "ERROR")
                    return False
                
                # 计算买入数量
                balance = account_info.get('balance', 0)
                quantity = self.calculate_position_size(balance, current_price)
                
                if quantity > 0:
                    order = self.api_client.place_order(
                        symbol=self.symbol,
                        side="buy",
                        quantity=quantity,
                        order_type="market"
                    )
                    
                    if 'error' not in order:
                        self.log(f"买入订单已提交: {quantity} {self.symbol} @ {current_price}", "INFO")
                        self.performance["total_trades"] += 1
                        return True
                    else:
                        self.log(f"买入订单失败: {order['error']}", "ERROR")
            
            elif signal == "SELL":
                # 获取当前持仓
                orders = self.api_client.get_orders("open")
                if 'error' not in orders:
                    # 这里应该检查实际持仓，简化处理
                    quantity = 0.001  # 假设卖出数量
                    
                    order = self.api_client.place_order(
                        symbol=self.symbol,
                        side="sell",
                        quantity=quantity,
                        order_type="market"
                    )
                    
                    if 'error' not in order:
                        self.log(f"卖出订单已提交: {quantity} {self.symbol} @ {current_price}", "INFO")
                        self.performance["total_trades"] += 1
                        return True
                    else:
                        self.log(f"卖出订单失败: {order['error']}", "ERROR")
            
            return False
            
        except Exception as e:
            self.log(f"执行交易失败: {str(e)}", "ERROR")
            return False
    
    def run(self):
        """运行交易机器人"""
        self.running = True
        self.log("交易机器人启动", "INFO")
        
        while self.running:
            try:
                # 获取市场数据
                market_data = self.get_market_data(self.symbol)
                if not market_data:
                    time.sleep(60)
                    continue
                
                # 计算技术指标
                indicators = self.calculate_technical_indicators(market_data)
                if indicators is None:
                    time.sleep(60)
                    continue
                
                # 获取交易信号
                current_price = market_data[-1]['close']
                signal, ai_info = self.get_trading_signal(indicators, current_price)
                
                # 记录AI分析信息
                if ai_info and ai_info.get('success', False):
                    self.log(f"当前价格: {current_price:.2f}, AI信号: {signal} (置信度: {ai_info.get('confidence', 0):.2f})", "INFO")
                    if ai_info.get('key_signals'):
                        self.log(f"关键信号: {', '.join(ai_info['key_signals'])}", "INFO")
                else:
                    self.log(f"当前价格: {current_price:.2f}, 技术分析信号: {signal}", "INFO")
                
                # 执行交易
                if signal in ["BUY", "SELL"]:
                    success = self.execute_trade(signal, current_price)
                    if success:
                        self.performance["successful_trades"] += 1
                
                # 更新胜率
                if self.performance["total_trades"] > 0:
                    self.performance["win_rate"] = (
                        self.performance["successful_trades"] / 
                        self.performance["total_trades"] * 100
                    )
                
                # 等待下次检查
                time.sleep(300)  # 5分钟检查一次
                
            except Exception as e:
                self.log(f"运行错误: {str(e)}", "ERROR")
                time.sleep(60)
        
        self.log("交易机器人停止", "INFO")
    
    def stop(self):
        """停止交易机器人"""
        self.running = False
    
    def get_performance(self):
        """获取性能统计"""
        return self.performance
    
    def get_logs(self):
        """获取日志"""
        return self.logs[-100:]  # 返回最近100条日志
