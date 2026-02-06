#!/usr/bin/env python3
"""
DCPI Agent - DeFi Protocol Integrity Agent
メインエントリポイント

スマートコントラクトの整合性分析と市場監視を行うエージェント
"""

import logging
import sys
import time
from typing import Optional
import argparse

from core import ProtocolAnalyzer, MarketMonitor

# ロギング設定
def setup_logging(level: str = "INFO"):
    """ロギングの初期化"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('dcpi-agent.log')
        ]
    )

logger = logging.getLogger(__name__)


class DCPIAgent:
    """
    DCPI Agent メインクラス
    
    各コアモジュールを統括し、分析・監視を実行
    """
    
    def __init__(self, api_key: Optional[str] = None, update_interval: int = 60):
        """
        初期化
        
        Args:
            api_key: BaseScan等のAPIキー
            update_interval: 監視更新間隔（秒）
        """
        logger.info("Initializing DCPI Agent...")
        self.analyzer = ProtocolAnalyzer(api_key=api_key)
        self.monitor = MarketMonitor(update_interval=update_interval)
        logger.info("DCPI Agent initialized successfully")
    
    def analyze_protocol(self, contract_address: str, network: str = "base"):
        """
        プロトコルの完全分析を実行
        
        Args:
            contract_address: コントラクトアドレス
            network: ネットワーク名
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Starting Protocol Analysis")
        logger.info(f"Contract: {contract_address}")
        logger.info(f"Network: {network}")
        logger.info(f"{'='*60}\n")
        
        # コントラクト分析
        result = self.analyzer.analyze_contract(contract_address, network)
        
        # 結果表示
        print(f"\n📊 Analysis Result for {contract_address}")
        print(f"{'─'*60}")
        print(f"Status: {result['status'].upper()}")
        print(f"Security Score: {result['score']}/100")
        print(f"\nIssues Found:")
        for issue in result['issues']:
            print(f"  • {issue}")
        print(f"\nDetails: {result['details']}")
        print(f"{'─'*60}\n")
        
        return result
    
    def monitor_market(self, tokens: list, duration: int = 300):
        """
        市場を監視
        
        Args:
            tokens: 監視するトークンのリスト
            duration: 監視時間（秒）、0で無限ループ
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Starting Market Monitoring")
        logger.info(f"Tokens: {', '.join(tokens)}")
        logger.info(f"Duration: {duration}s" if duration > 0 else "Duration: continuous")
        logger.info(f"{'='*60}\n")
        
        # アラート設定（5%変動で通知）
        for token in tokens:
            self.monitor.set_alert(token, 5.0)
        
        start_time = time.time()
        iteration = 0
        
        try:
            while True:
                iteration += 1
                print(f"\n📈 Market Update #{iteration} ({time.strftime('%H:%M:%S')})")
                print(f"{'─'*60}")
                
                for token in tokens:
                    # 価格取得
                    price_data = self.monitor.get_price(token)
                    if price_data:
                        trend = self.monitor.get_price_trend(token)
                        trend_emoji = {'bullish': '📈', 'bearish': '📉', 'neutral': '➡️'}.get(trend, '❓')
                        
                        print(f"{token:8} ${price_data['price']:10,.2f} "
                              f"({price_data['change_24h']:+.2f}%) "
                              f"{trend_emoji} {trend or 'N/A'}")
                        
                        # アラートチェック
                        alerts = self.monitor.check_alerts(token)
                        for alert in alerts:
                            print(f"  {alert}")
                
                print(f"{'─'*60}")
                
                # 継続時間チェック
                if duration > 0 and (time.time() - start_time) >= duration:
                    logger.info("Monitoring duration completed")
                    break
                
                # 次の更新まで待機
                time.sleep(self.monitor.update_interval)
                
        except KeyboardInterrupt:
            logger.info("\nMonitoring stopped by user")
    
    def run_demo(self):
        """デモンストレーション実行"""
        print("\n" + "="*60)
        print("🚀 DCPI Agent - Demo Mode")
        print("="*60)
        
        # 1. コントラクト分析デモ
        print("\n[1] Smart Contract Analysis Demo")
        self.analyze_protocol("0x1234567890abcdef1234567890abcdef12345678", "base")
        
        time.sleep(2)
        
        # 2. 市場監視デモ（30秒間）
        print("\n[2] Market Monitoring Demo (30 seconds)")
        self.monitor_market(['ETH', 'BTC', 'BASE'], duration=30)
        
        print("\n✅ Demo completed!")


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='DCPI Agent - DeFi Protocol Integrity Agent')
    parser.add_argument('--mode', choices=['demo', 'analyze', 'monitor'], 
                        default='demo', help='実行モード')
    parser.add_argument('--contract', type=str, help='分析対象のコントラクトアドレス')
    parser.add_argument('--network', type=str, default='base', help='ネットワーク名')
    parser.add_argument('--tokens', type=str, nargs='+', 
                        default=['ETH', 'BTC'], help='監視するトークン')
    parser.add_argument('--duration', type=int, default=300, 
                        help='監視時間（秒）、0で無限ループ')
    parser.add_argument('--log-level', type=str, default='INFO',
                        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                        help='ログレベル')
    
    args = parser.parse_args()
    
    # ロギング設定
    setup_logging(args.log_level)
    
    # エージェント初期化
    agent = DCPIAgent()
    
    try:
        if args.mode == 'demo':
            agent.run_demo()
        
        elif args.mode == 'analyze':
            if not args.contract:
                logger.error("--contract is required for analyze mode")
                sys.exit(1)
            agent.analyze_protocol(args.contract, args.network)
        
        elif args.mode == 'monitor':
            agent.monitor_market(args.tokens, args.duration)
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
