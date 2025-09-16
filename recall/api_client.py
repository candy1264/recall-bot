import requests
import time
import hmac
import hashlib
from urllib.parse import urlencode
from typing import Dict, List, Optional

class BinanceAPIClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = "https://api.binance.com"):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'X-MBX-APIKEY': self.api_key,
            'Content-Type': 'application/json'
        })
    
    def _generate_signature(self, params: dict) -> str:
        """生成API签名"""
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
    
    def _make_request(self, method: str, endpoint: str, params: dict = None, signed: bool = False) -> dict:
        """发送API请求"""
        if params is None:
            params = {}
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['signature'] = self._generate_signature(params)
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method.upper() == 'GET':
                response = self.session.get(url, params=params, timeout=10)
            elif method.upper() == 'POST':
                response = self.session.post(url, params=params, timeout=10)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, params=params, timeout=10)
            else:
                return {'error': f'Unsupported HTTP method: {method}'}
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            return {'error': f'Request failed: {str(e)}'}
        except ValueError as e:
            return {'error': f'Invalid JSON response: {str(e)}'}
    
    def get_server_time(self) -> dict:
        """获取服务器时间"""
        return self._make_request('GET', '/api/v3/time')
    
    def get_exchange_info(self) -> dict:
        """获取交易规则和交易对信息"""
        return self._make_request('GET', '/api/v3/exchangeInfo')
    
    def get_symbol_info(self, symbol: str) -> dict:
        """获取特定交易对信息"""
        exchange_info = self.get_exchange_info()
        if 'error' in exchange_info:
            return exchange_info
        
        for symbol_info in exchange_info.get('symbols', []):
            if symbol_info['symbol'] == symbol:
                return symbol_info
        
        return {'error': f'Symbol {symbol} not found'}
    
    def get_klines(self, symbol: str, interval: str = '1m', limit: int = 100) -> dict:
        """获取K线数据"""
        params = {
            'symbol': symbol,
            'interval': interval,
            'limit': limit
        }
        return self._make_request('GET', '/api/v3/klines', params)
    
    def get_ticker_price(self, symbol: str) -> dict:
        """获取最新价格"""
        params = {'symbol': symbol}
        return self._make_request('GET', '/api/v3/ticker/price', params)
    
    def get_24hr_ticker(self, symbol: str = None) -> dict:
        """获取24小时价格变动统计"""
        params = {}
        if symbol:
            params['symbol'] = symbol
        return self._make_request('GET', '/api/v3/ticker/24hr', params)
    
    def get_account_info(self) -> dict:
        """获取账户信息"""
        return self._make_request('GET', '/api/v3/account', signed=True)
    
    def get_orders(self, symbol: str = None, status: str = None) -> dict:
        """获取订单信息"""
        params = {}
        if symbol:
            params['symbol'] = symbol
        if status:
            params['status'] = status
        return self._make_request('GET', '/api/v3/allOrders', params, signed=True)
    
    def place_order(self, symbol: str, side: str, order_type: str, 
                   quantity: float = None, price: float = None, 
                   time_in_force: str = 'GTC') -> dict:
        """下单"""
        params = {
            'symbol': symbol,
            'side': side.upper(),
            'type': order_type.upper(),
            'timeInForce': time_in_force
        }
        
        if quantity:
            params['quantity'] = quantity
        if price:
            params['price'] = price
        
        return self._make_request('POST', '/api/v3/order', params, signed=True)
    
    def cancel_order(self, symbol: str, order_id: int) -> dict:
        """取消订单"""
        params = {
            'symbol': symbol,
            'orderId': order_id
        }
        return self._make_request('DELETE', '/api/v3/order', params, signed=True)
    
    def get_order_status(self, symbol: str, order_id: int) -> dict:
        """查询订单状态"""
        params = {
            'symbol': symbol,
            'orderId': order_id
        }
        return self._make_request('GET', '/api/v3/order', params, signed=True)
    
    def get_my_trades(self, symbol: str, limit: int = 100) -> dict:
        """获取账户成交历史"""
        params = {
            'symbol': symbol,
            'limit': limit
        }
        return self._make_request('GET', '/api/v3/myTrades', params, signed=True)
    
    def test_connectivity(self) -> dict:
        """测试连接"""
        return self._make_request('GET', '/api/v3/ping')
    
    def get_order_book(self, symbol: str, limit: int = 100) -> dict:
        """获取深度信息"""
        params = {
            'symbol': symbol,
            'limit': limit
        }
        return self._make_request('GET', '/api/v3/depth', params)
    
    def get_recent_trades(self, symbol: str, limit: int = 100) -> dict:
        """获取最近成交"""
        params = {
            'symbol': symbol,
            'limit': limit
        }
        return self._make_request('GET', '/api/v3/trades', params)
