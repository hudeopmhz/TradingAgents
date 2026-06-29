import os
import sys
from datetime import date

# --- 1. Environment Setup ---
# Set a dummy key to satisfy LangChain/OpenAI checks (never actually used)
os.environ["OPENAI_API_KEY"] = "sk-dummy-key-for-local"
os.environ["POLYGON_API_KEY"] = "9gJXSzlxsEh4TaCNEDMhTQec9erJzX7X"
os.environ["BENZINGA_API_KEY"] = "bz.WI6CFUON4PPABXSFDRZT66YSOIYQ2NOM"
os.environ["FINNHUB_API_KEY"] = "d90etchr01qk8bflak80d90etchr01qk8bflak8g"  # <--- REPLACE THIS

# --- 2. Configuration ---
from tradingagents.default_config import DEFAULT_CONFIG

def get_local_config():
    config = DEFAULT_CONFIG.copy()
    
    # Force Ollama Provider
    config["llm_provider"] = "ollama"
    config["base_url"] = "http://localhost:11434"
    
    # --- MODEL ASSIGNMENTS ---
    # 1. Deep Thinker (Math/Strategy): Fits in 24GB VRAM
    config["deep_think_llm"] = "qwen3:32b"
    
    # 2. Researcher (News/Filtering): Uses 96GB RAM (High Accuracy) 
    config["quick_think_llm"] = "llama3.3:70b"
    
    # 3. Coder (Execution): Fits in 24GB VRAM
    config["coder_llm"] = "qwen3-coder:30b"
    
    # --- TWEAKS FOR LOCAL HARDWARE ---
    config["max_debate_rounds"] = 1  # Reduce to 1 for faster local inference
    config["enable_risk_management"] = True
    config["online_tools"] = True    # Enable live news/data fetching
    
    return config

# --- 3. Main Execution ---
if __name__ == "__main__":
    print("Initializing Local Autonomous Trading Agent...")
    print("Ensure Ollama is running in the background.")
    
    try:
        # Import inside try-block to catch missing dependencies early
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        
        config = get_local_config()
        ta = TradingAgentsGraph(debug=True, config=config)
        
        print("\nSystem Ready.")
        ticker = input("Enter ticker to analyze (e.g., NVDA, BTC-USD): ").strip()
        
        if not ticker:
            print("No ticker provided. Exiting.")
            sys.exit(1)

        print(f"\nStarting deep dive research on {ticker}...")
        print("   - Filtering news with Llama 3.3 70B (RAM Offload)...")
        print("   - Analyzing math with Qwen3 32B (VRAM)...")
        print("   - This may take 1-2 minutes depending on RAM speed.\n")
        
        # Run the agent propagation
        today = date.today().strftime("%Y-%m-%d")
        _, decision = ta.propagate(ticker, today)
        
        print("\n" + "="*40)
        print("FINAL TRADING SIGNAL")
        print("="*40)
        print(decision)
        print("="*40)
        
    except ModuleNotFoundError as e:
        print(f"\nMissing Dependency: {e}")
        print("Solution: Run 'pip install langchain-ollama langgraph'")
        sys.exit(1)
    except Exception as e:
        print(f"\nCritical Error: {e}")
        print("\nTroubleshooting:")
        print("   1. Check if Ollama is running (try 'ollama list' in another terminal).")
        print("   2. Verify your FINNHUB_API_KEY is set correctly in the script.")
        print("   3. Ensure models are pulled: 'ollama pull qwen3:32b', 'llama3.3:70b', 'qwen3-coder:30b'.")