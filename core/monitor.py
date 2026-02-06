"""
Market Monitor Module
市場価格やイベントを監視するモジュール
"""

import logging
from typing import Dict, List, Optional
import time
import random

logger = logging.getLogger(__name__)


class MarketMonitor:
    """
    市場価格やブロックチェーンイベントを監視するクラス
    
    主な機能:
    - トークン価格の取得
    - 価格変動の監視
    - イベントログの監視（将来実装）
    """
    
    def __init__(self, update_interval: int = 60):
        """
        初期化
        
        Args:
            update_interval: 更新間隔（秒）
        """
        self.update_interval = update_interval
        self.price_cache: Dict[str, Dict] = {}
        self.price_history: Dict[str, List[float]] = {}
        self.alert_thresholds: Dict[str, float] = {}
        logger.info(f"MarketMonitor initialized (interval: {update_interval}s)")
    
    def get_price(self, token_symbol: str, pair: str = "USD") -> Optional[Dict[str, any]]:
        """
        トークンの現在価格を取得
        
        Args:
            token_symbol: トークンシンボル (ETH, BTC, etc.)
            pair: 取引ペア (USD, USDT, etc.)
        
        Returns:
            価格情報の辞書:
            {{
                'symbol': str,
                'price': float,
                'change_24h': float,
                'volume_24h': float,
                'timestamp': float
            }}
        """
        logger.info(f"Fetching price for {token_symbol}/{pair}")
        
        # モック実装: 実際にはCoinGecko API等を使用
        # TODO: 実装時には requests を使用して API 呼び出し
        try:
            # シミュレート: ランダムな価格データ
            base_prices = {
                'ETH': 3000.0,
                'BTC': 50000.0,
                'BASE': 1.5,
                'USDC': 1.0
            }
            
            base_price = base_prices.get(token_symbol.upper(), 100.0)
            # ランダムな変動を追加
            current_price = base_price * (1 + random.uniform(-0.05, 0.05))
            change_24h = random.uniform(-10, 10)
            volume_24h = random.uniform(1000000, 100000000)
            
            price_data = {
                'symbol': token_symbol.upper(),
                'pair': pair,
                'price': round(current_price, 2),
                'change_24h': round(change_24h, 2),
                'volume_24h': round(volume_24h, 2),
                'timestamp': time.time()
            }
            
            # キャッシュと履歴に保存
            cache_key = f"{token_symbol}/{pair}"
            self.price_cache[cache_key] = price_data
            
            if cache_key not in self.price_history:
                self.price_history[cache_key] = []
            self.price_history[cache_key].append(current_price)
            
            # 履歴は最新100件まで保持
            if len(self.price_history[cache_key]) > 100:
                self.price_history[cache_key].pop(0)
            
            logger.info(f"Price fetched: {token_symbol} = ${current_price:.2f}")
            return price_data
            
        except Exception as e:
            logger.error(f"Failed to fetch price: {e}")
            return None
    
    def set_alert(self, token_symbol: str, threshold_percent: float):
        """
        価格変動アラートの閾値を設定
        
        Args:
            token_symbol: トークンシンボル
            threshold_percent: 変動率の閾値（%）
        """
        self.alert_thresholds[token_symbol.upper()] = threshold_percent
        logger.info(f"Alert set for {token_symbol}: ±{threshold_percent}%")
    
    def check_alerts(self, token_symbol: str) -> List[str]:
        """
        価格変動アラートをチェック
        
        Args:
            token_symbol: トークンシンボル
        
        Returns:
            アラートメッセージのリスト
        """
        alerts = []
        symbol = token_symbol.upper()
        
        if symbol not in self.alert_thresholds:
            return alerts
        
        cache_key = f"{symbol}/USD"
        if cache_key not in self.price_cache:
            return alerts
        
        price_data = self.price_cache[cache_key]
        change = abs(price_data['change_24h'])
        threshold = self.alert_thresholds[symbol]
        
        if change >= threshold:
            alerts.append(
                f"🚨 {symbol} price change: {price_data['change_24h']:+.2f}% "
                f"(threshold: ±{threshold}%)"
            )
            logger.warning(f"Alert triggered for {symbol}")
        
        return alerts
    
    def get_price_trend(self, token_symbol: str, pair: str = "USD") -> Optional[str]:
        """
        価格トレンドを分析
        
        Args:
            token_symbol: トークンシンボル
            pair: 取引ペア
        
        Returns:
            トレンド: 'bullish' | 'bearish' | 'neutral' | None
        """
        cache_key = f"{token_symbol}/{pair}"
        
        if cache_key not in self.price_history or len(self.price_history[cache_key]) < 5:
            logger.debug("Insufficient data for trend analysis")
            return None
        
        history = self.price_history[cache_key][-10:]  # 最新10件
        
        # 簡易トレンド分析: 移動平均の傾き
        if len(history) >= 2:
            recent_avg = sum(history[-3:]) / 3
            older_avg = sum(history[:3]) / 3
            
            change_percent = ((recent_avg - older_avg) / older_avg) * 100
            
            if change_percent > 2:
                return 'bullish'
            elif change_percent < -2:
                return 'bearish'
            else:
                return 'neutral'
        
        return None
    
    def monitor_events(self, contract_address: str, event_name: str) -> List[Dict]:
        """
        スマートコントラクトのイベントを監視（モック）
        
        Args:
            contract_address: コントラクトアドレス
            event_name: イベント名
        
        Returns:
            イベントログのリスト
        """
        logger.info(f"Monitoring events: {event_name} at {contract_address}")
        
        # モック実装: 実際には web3.py を使用してイベントログを取得
        # TODO: 実装時には Web3 を使用
        
        # シミュレート: ランダムなイベントログ
        mock_events = []
        if random.random() > 0.7:  # 30%の確率でイベント発生
            mock_events.append({
                'event': event_name,
                'contract': contract_address,
                'block_number': random.randint(1000000, 2000000),
                'timestamp': time.time(),
                'data': {
                    'from': '0x' + '1' * 40,
                    'to': '0x' + '2' * 40,
                    'value': random.randint(1, 1000)
                }
            })
        
        logger.info(f"Found {len(mock_events)} events")
        return mock_events
