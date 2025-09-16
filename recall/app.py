from flask import Flask, render_template, request, jsonify
import json
import threading
import time
from trading_bot import TradingBot
from api_client import BinanceAPIClient

app = Flask(__name__)

# 全局变量
trading_bot = None
bot_thread = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_bot():
    global trading_bot, bot_thread
    
    try:
        config = request.json
        api_key = config.get('api_key')
        api_secret = config.get('api_secret')
        
        if not api_key or not api_secret:
            return jsonify({'error': 'API密钥不能为空'}), 400
        
        # 创建API客户端
        api_client = BinanceAPIClient(api_key, api_secret)
        
        # 创建交易机器人
        trading_bot = TradingBot(api_client, config)
        
        # 在单独线程中运行机器人
        bot_thread = threading.Thread(target=trading_bot.run)
        bot_thread.daemon = True
        bot_thread.start()
        
        return jsonify({'message': '交易机器人已启动'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stop', methods=['POST'])
def stop_bot():
    global trading_bot
    
    try:
        if trading_bot:
            trading_bot.stop()
            return jsonify({'message': '交易机器人已停止'})
        else:
            return jsonify({'error': '没有运行的交易机器人'}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/status')
def get_status():
    global trading_bot
    
    if trading_bot:
        return jsonify({
            'running': trading_bot.running,
            'performance': trading_bot.get_performance(),
            'logs': trading_bot.get_logs()
        })
    else:
        return jsonify({
            'running': False,
            'performance': {},
            'logs': []
        })

@app.route('/api/config', methods=['GET', 'POST'])
def config():
    if request.method == 'POST':
        # 保存配置
        config = request.json
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return jsonify({'message': '配置已保存'})
    else:
        # 读取配置
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
            return jsonify(config)
        except FileNotFoundError:
            return jsonify({
                'symbols': ['BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'DOTUSDT'],
                'strategies': ['rsi_macd', 'sma_cross', 'bollinger'],
                'use_ai': False,
                'deepseek_api_key': ''
            })

@app.route('/api/test-deepseek', methods=['POST'])
def test_deepseek():
    try:
        data = request.json
        api_key = data.get('api_key')
        
        if not api_key:
            return jsonify({'error': 'DeepSeek API密钥不能为空'}), 400
        
        from deepseek_client import DeepSeekClient
        client = DeepSeekClient(api_key)
        result = client.test_connection()
        
        if result.get('success', False):
            return jsonify({'message': 'DeepSeek API连接成功'})
        else:
            return jsonify({'error': result.get('error', '连接失败')}), 400
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)