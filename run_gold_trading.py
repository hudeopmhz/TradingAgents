#!/usr/bin/env python3
"""
Gold Trading Script - Run gold trading analysis and generate signals
"""

import os
import sys
from datetime import datetime, timedelta

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tradingagents.agents.gold_trader import gold_trader

def run_gold_analysis():
    """Run analysis for gold (XAUUSD) and generate trading signals."""
    
    try:
        print("Running gold analysis for XAUUSD")
        # Get current date
        trade_date = datetime.now().strftime("%Y-%m-%d")
        
        # Generate trading report using our gold trader
        report = gold_trader.get_gold_trading_report(trade_date)
        print(report)
        
        return report
        
    except Exception as e:
        print(f"Error running gold analysis: {e}")
        return None

if __name__ == "__main__":
    run_gold_analysis()
