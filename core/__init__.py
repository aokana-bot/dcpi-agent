"""
DCPI Agent - Core Module
DeFi Protocol Integrity Agent
"""

from .analyzer import ProtocolAnalyzer
from .monitor import MarketMonitor

__all__ = ['ProtocolAnalyzer', 'MarketMonitor']
__version__ = '0.1.0'
