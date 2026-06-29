from datetime import datetime
from tradingagents.dataflows.y_finance import get_YFin_data_online

def get_gold_price():
    """Get the current gold price (GC=F symbol)."""
    try:
        # Get data for today
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Using GC=F which is the Yahoo Finance symbol for Gold Futures
        result = get_YFin_data_online("GC=F", today, today)
        
        # Parse the result to extract just the price information
        lines = result.strip().split('\n')
        
        # Skip header lines and get the actual data
        data_lines = [line for line in lines if not line.startswith('#') and line.strip()]
        
        # The second element (index 1) should be the actual data line
        if len(data_lines) >= 2:
            # The second line contains the actual price info (first is header)
            data_line = data_lines[1]  
            parts = data_line.split(',')
            
            if len(parts) >= 5:  # Open, High, Low, Close, Adj Close
                close_price = parts[4]
                return float(close_price)
        
        return None
        
    except Exception as e:
        print(f"Error getting gold price: {e}")
        return None

if __name__ == "__main__":
    print("Current Gold Price (GC=F):")
    price = get_gold_price()
    if price:
        print(f"${price:.2f}")
    else:
        print("Could not retrieve gold price")
