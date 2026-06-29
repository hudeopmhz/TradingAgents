"""
Gold Trading Agent for XAUUSD (Gold) with technical analysis and trading signals.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import numpy as np
import pandas as pd

from tradingagents.dataflows import (
    get_gold_indicators,
    get_gold_data_online,
    get_gold_stats_indicators_window
)
from tradingagents.llm_clients import create_llm_client


class GoldTrader:
    """A trading agent specialized for gold (XAUUSD) analysis and signal generation."""
    
    def __init__(self, llm_model: str = "gpt-4-turbo"):
        self.llm_model = llm_model
        self.llm_client = create_llm_client("openai", llm_model).get_llm()
        
    def analyze_gold_market(self, curr_date: str = None) -> Dict:
        """
        Analyze gold market conditions and generate trading signals.
        
        Args:
            curr_date (str): Current date in YYYY-MM-DD format. If None, uses today.
            
        Returns:
            Dict containing market analysis and trading recommendations.
        """
        if curr_date is None:
            curr_date = datetime.now().strftime("%Y-%m-%d")
            
        try:
            # Get current gold price data
            price_data = self.get_gold_price_data(curr_date)
            
            # Get technical indicators
            indicators = self.get_gold_indicators(curr_date)
            
            # Analyze market conditions
            analysis = self.generate_market_analysis(price_data, indicators, curr_date)
            
            # Generate trading signals
            signal = self.generate_trading_signal(analysis, price_data, indicators)
            
            return {
                "date": curr_date,
                "price_data": price_data,
                "indicators": indicators,
                "market_analysis": analysis,
                "trading_signal": signal
            }
            
        except Exception as e:
            return {
                "error": f"Failed to analyze gold market: {str(e)}",
                "date": curr_date
            }
    
    def get_gold_price_data(self, curr_date: str) -> Dict:
        """Get current gold price data."""
        try:
            # Get 30 days of gold data for analysis
            end_date = datetime.strptime(curr_date, "%Y-%m-%d")
            start_date = end_date - timedelta(days=30)
            
            data = get_gold_data_online(
                symbol="XAUUSD",
                start_date=start_date.strftime("%Y-%m-%d"),
                end_date=curr_date
            )
            
            # Parse CSV data into DataFrame for analysis
            lines = data.strip().split('\n')
            if len(lines) < 2:
                return {"error": "No data available"}
                
            # Extract price data (skip header)
            price_lines = [line for line in lines[3:] if line.strip()]  # Skip header lines
            
            if not price_lines:
                return {"error": "No price data available"}
                
            # Get last row (latest price)
            latest_row = price_lines[-1].split(',')
            
            if len(latest_row) < 5:
                return {"error": "Incomplete price data"}
                
            return {
                "current_price": float(latest_row[4]),  # Close price
                "open_price": float(latest_row[1]),     # Open price
                "high_price": float(latest_row[2]),     # High price
                "low_price": float(latest_row[3]),      # Low price
                "volume": int(float(latest_row[6])) if latest_row[6] else 0,  # Volume
                "timestamp": curr_date
            }
            
        except Exception as e:
            return {"error": f"Failed to get gold price data: {str(e)}"}
    
    def get_gold_indicators(self, curr_date: str) -> Dict:
        """Get key technical indicators for gold."""
        try:
            # Get multiple indicators for comprehensive analysis
            indicators = {}
            
            # Moving averages
            sma_20 = get_gold_indicators("XAUUSD", "close_20_sma", curr_date)
            sma_50 = get_gold_indicators("XAUUSD", "close_50_sma", curr_date)
            ema_10 = get_gold_indicators("XAUUSD", "close_10_ema", curr_date)
            
            # Momentum indicators
            rsi = get_gold_indicators("XAUUSD", "rsi", curr_date)
            macd = get_gold_indicators("XAUUSD", "macd", curr_date)
            macds = get_gold_indicators("XAUUSD", "macds", curr_date)
            
            # Volatility indicators
            atr = get_gold_indicators("XAUUSD", "atr", curr_date)
            boll_ub = get_gold_indicators("XAUUSD", "boll_ub", curr_date)
            boll_lb = get_gold_indicators("XAUUSD", "boll_lb", curr_date)
            
            # Volume indicators
            mfi = get_gold_indicators("XAUUSD", "mfi", curr_date)
            vwma = get_gold_indicators("XAUUSD", "vwma", curr_date)
            
            indicators.update({
                "sma_20": sma_20,
                "sma_50": sma_50,
                "ema_10": ema_10,
                "rsi": rsi,
                "macd": macd,
                "macds": macds,
                "atr": atr,
                "boll_ub": boll_ub,
                "boll_lb": boll_lb,
                "mfi": mfi,
                "vwma": vwma
            })
            
            return indicators
            
        except Exception as e:
            return {"error": f"Failed to get gold indicators: {str(e)}"}
    
    def generate_market_analysis(self, price_data: Dict, indicators: Dict, curr_date: str) -> Dict:
        """Generate comprehensive market analysis based on price data and indicators."""
        try:
            analysis = {}
            
            # Basic price analysis
            if "current_price" in price_data and "open_price" in price_data:
                current = price_data["current_price"]
                open_price = price_data["open_price"]
                change_percent = ((current - open_price) / open_price) * 100
                
                analysis["price_change"] = {
                    "current": current,
                    "open": open_price,
                    "change_percent": change_percent
                }
                
                # Determine trend based on price movement
                if change_percent > 1:
                    analysis["trend"] = "upward"
                elif change_percent < -1:
                    analysis["trend"] = "downward"
                else:
                    analysis["trend"] = "sideways"
            
            # Moving average analysis
            ma_analysis = self.analyze_moving_averages(indicators)
            analysis["moving_averages"] = ma_analysis
            
            # Momentum analysis
            momentum_analysis = self.analyze_momentum(indicators)
            analysis["momentum"] = momentum_analysis
            
            # Volatility analysis
            volatility_analysis = self.analyze_volatility(indicators)
            analysis["volatility"] = volatility_analysis
            
            # Support and resistance levels
            support_resistance = self.calculate_support_resistance(price_data, indicators)
            analysis["support_resistance"] = support_resistance
            
            return analysis
            
        except Exception as e:
            return {"error": f"Failed to generate market analysis: {str(e)}"}
    
    def analyze_moving_averages(self, indicators: Dict) -> Dict:
        """Analyze moving average relationships."""
        try:
            ma_data = {}
            
            if "sma_20" in indicators and "sma_50" in indicators:
                sma_20 = float(indicators["sma_20"]) if indicators["sma_20"] not in ["", "N/A"] else None
                sma_50 = float(indicators["sma_50"]) if indicators["sma_50"] not in ["", "N/A"] else None
                
                if sma_20 is not None and sma_50 is not None:
                    ma_data["sma_20"] = sma_20
                    ma_data["sma_50"] = sma_50
                    
                    # Check for golden/death cross
                    if sma_20 > sma_50:
                        ma_data["cross"] = "golden"
                    elif sma_20 < sma_50:
                        ma_data["cross"] = "death"
                    else:
                        ma_data["cross"] = "neutral"
            
            return ma_data
            
        except Exception as e:
            return {"error": f"Failed to analyze moving averages: {str(e)}"}
    
    def analyze_momentum(self, indicators: Dict) -> Dict:
        """Analyze momentum indicators."""
        try:
            momentum = {}
            
            if "rsi" in indicators:
                rsi = float(indicators["rsi"]) if indicators["rsi"] not in ["", "N/A"] else None
                if rsi is not None:
                    if rsi > 70:
                        momentum["rsi_status"] = "overbought"
                    elif rsi < 30:
                        momentum["rsi_status"] = "oversold"
                    else:
                        momentum["rsi_status"] = "neutral"
                    momentum["rsi_value"] = rsi
            
            if "macd" in indicators and "macds" in indicators:
                macd = float(indicators["macd"]) if indicators["macd"] not in ["", "N/A"] else None
                macds = float(indicators["macds"]) if indicators["macds"] not in ["", "N/A"] else None
                
                if macd is not None and macds is not None:
                    momentum["macd_value"] = macd
                    momentum["macds_value"] = macds
                    
                    # MACD crossover signals
                    if macd > macds:
                        momentum["macd_signal"] = "bullish"
                    elif macd < macds:
                        momentum["macd_signal"] = "bearish"
                    else:
                        momentum["macd_signal"] = "neutral"
            
            return momentum
            
        except Exception as e:
            return {"error": f"Failed to analyze momentum: {str(e)}"}
    
    def analyze_volatility(self, indicators: Dict) -> Dict:
        """Analyze volatility indicators."""
        try:
            volatility = {}
            
            if "atr" in indicators:
                atr = float(indicators["atr"]) if indicators["atr"] not in ["", "N/A"] else None
                if atr is not None:
                    volatility["atr_value"] = atr
                    
                    # Determine volatility level based on ATR
                    if atr > 20:
                        volatility["volatility_level"] = "high"
                    elif atr < 10:
                        volatility["volatility_level"] = "low"
                    else:
                        volatility["volatility_level"] = "medium"
            
            return volatility
            
        except Exception as e:
            return {"error": f"Failed to analyze volatility: {str(e)}"}
    
    def calculate_support_resistance(self, price_data: Dict, indicators: Dict) -> Dict:
        """Calculate support and resistance levels."""
        try:
            levels = {}
            
            if "boll_lb" in indicators:
                lower_band = float(indicators["boll_lb"]) if indicators["boll_lb"] not in ["", "N/A"] else None
                if lower_band is not None:
                    levels["support"] = lower_band
            
            if "boll_ub" in indicators:
                upper_band = float(indicators["boll_ub"]) if indicators["boll_ub"] not in ["", "N/A"] else None
                if upper_band is not None:
                    levels["resistance"] = upper_band
            
            # Use current price as reference point for analysis
            if "current_price" in price_data:
                current = price_data["current_price"]
                if "support" in levels and "resistance" in levels:
                    support = levels["support"]
                    resistance = levels["resistance"]
                    
                    # Calculate distance from current price to support/resistance
                    support_distance = ((current - support) / support) * 100
                    resistance_distance = ((resistance - current) / current) * 100
                    
                    levels["support_distance"] = support_distance
                    levels["resistance_distance"] = resistance_distance
            
            return levels
            
        except Exception as e:
            return {"error": f"Failed to calculate support/resistance: {str(e)}"}
    
    def generate_trading_signal(self, analysis: Dict, price_data: Dict, indicators: Dict) -> Dict:
        """Generate buy/sell/hold signal based on market analysis."""
        try:
            signal = {
                "action": "hold",  # Default to hold
                "reasoning": "",
                "price_point": None,
                "stop_loss": None,
                "take_profit": None
            }
            
            if "error" in analysis or "error" in price_data:
                signal["reasoning"] = "Insufficient data for reliable signal"
                return signal
            
            # Get current price
            current_price = price_data.get("current_price", 0)
            
            # Analyze moving averages for trend
            ma_analysis = analysis.get("moving_averages", {})
            momentum_analysis = analysis.get("momentum", {})
            volatility_analysis = analysis.get("volatility", {})
            
            reasoning_parts = []
            
            # Trend Analysis
            if "cross" in ma_analysis:
                if ma_analysis["cross"] == "golden":
                    signal["action"] = "buy"
                    reasoning_parts.append("Golden cross detected (20-day MA crossing above 50-day MA)")
                elif ma_analysis["cross"] == "death":
                    signal["action"] = "sell"
                    reasoning_parts.append("Death cross detected (20-day MA crossing below 50-day MA)")
            
            # Momentum Analysis
            if "rsi_status" in momentum_analysis:
                rsi_status = momentum_analysis["rsi_status"]
                if rsi_status == "oversold":
                    if signal["action"] == "hold":
                        signal["action"] = "buy"
                        reasoning_parts.append("RSI indicates oversold conditions, potential buy signal")
                elif rsi_status == "overbought":
                    if signal["action"] == "hold":
                        signal["action"] = "sell"
                        reasoning_parts.append("RSI indicates overbought conditions, potential sell signal")
            
            # MACD Analysis
            if "macd_signal" in momentum_analysis:
                macd_signal = momentum_analysis["macd_signal"]
                if macd_signal == "bullish":
                    if signal["action"] == "hold":
                        signal["action"] = "buy"
                        reasoning_parts.append("MACD bullish crossover detected")
                elif macd_signal == "bearish":
                    if signal["action"] == "hold":
                        signal["action"] = "sell"
                        reasoning_parts.append("MACD bearish crossover detected")
            
            # Set price points based on analysis
            if signal["action"] in ["buy", "sell"]:
                # Calculate stop loss and take profit levels
                atr_value = volatility_analysis.get("atr_value", 10)
                
                if signal["action"] == "buy":
                    signal["price_point"] = current_price
                    signal["stop_loss"] = current_price - (atr_value * 1.5)  # 1.5x ATR stop loss
                    signal["take_profit"] = current_price + (atr_value * 3)  # 3x ATR take profit
                    
                    reasoning_parts.append(f"Set buy price at {current_price:.2f}")
                    reasoning_parts.append(f"Stop loss at {signal['stop_loss']:.2f}")
                    reasoning_parts.append(f"Take profit at {signal['take_profit']:.2f}")
                    
                elif signal["action"] == "sell":
                    signal["price_point"] = current_price
                    signal["stop_loss"] = current_price + (atr_value * 1.5)  # 1.5x ATR stop loss
                    signal["take_profit"] = current_price - (atr_value * 3)  # 3x ATR take profit
                    
                    reasoning_parts.append(f"Set sell price at {current_price:.2f}")
                    reasoning_parts.append(f"Stop loss at {signal['stop_loss']:.2f}")
                    reasoning_parts.append(f"Take profit at {signal['take_profit']:.2f}")
            
            # If no strong signal, default to hold
            if signal["action"] == "hold":
                signal["reasoning"] = "No clear buy/sell signal detected. Market conditions are neutral."
            else:
                signal["reasoning"] = "; ".join(reasoning_parts)
            
            return signal
            
        except Exception as e:
            return {
                "error": f"Failed to generate trading signal: {str(e)}",
                "action": "hold",
                "reasoning": "Error in generating signal"
            }
    
    def get_gold_trading_report(self, curr_date: str = None) -> str:
        """
        Generate a comprehensive gold trading report.
        
        Args:
            curr_date (str): Current date in YYYY-MM-DD format. If None, uses today.
            
        Returns:
            Formatted string with the complete trading report.
        """
        if curr_date is None:
            curr_date = datetime.now().strftime("%Y-%m-%d")
            
        analysis = self.analyze_gold_market(curr_date)
        
        if "error" in analysis:
            return f"Error generating report: {analysis['error']}"
        
        # Format the report
        report = f"""
# Gold Trading Report for XAUUSD (Gold) - {analysis['date']}

## Market Overview
- Current Price: ${analysis['price_data'].get('current_price', 'N/A'):.2f}
- Price Change: {analysis['market_analysis'].get('price_change', {}).get('change_percent', 0):.2f}%

## Technical Analysis
"""

        # Add moving average analysis
        ma = analysis['market_analysis'].get('moving_averages', {})
        if 'sma_20' in ma and 'sma_50' in ma:
            report += f"- SMA 20: ${ma['sma_20']:.2f}\n"
            report += f"- SMA 50: ${ma['sma_50']:.2f}\n"
            if 'cross' in ma:
                report += f"- Trend Signal: {ma['cross']}\n"

        # Add momentum indicators
        momentum = analysis['market_analysis'].get('momentum', {})
        if 'rsi_value' in momentum:
            report += f"- RSI: {momentum['rsi_value']:.2f}\n"
        if 'macd_signal' in momentum:
            report += f"- MACD Signal: {momentum['macd_signal']}\n"

        # Add volatility
        volatility = analysis['market_analysis'].get('volatility', {})
        if 'atr_value' in volatility:
            report += f"- ATR: ${volatility['atr_value']:.2f}\n"

        # Add trading signal
        signal = analysis['trading_signal']
        report += f"\n## Trading Signal\n"
        report += f"Action: {signal['action'].upper()}\n"
        report += f"Reasoning: {signal['reasoning']}\n"
        
        if signal['price_point']:
            report += f"Price Point: ${signal['price_point']:.2f}\n"
            report += f"Stop Loss: ${signal['stop_loss']:.2f}\n"
            report += f"Take Profit: ${signal['take_profit']:.2f}\n"

        return report


# Create a global instance for easy access
gold_trader = GoldTrader()