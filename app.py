import streamlit as st
import os
from datetime import date
import pandas as pd
import plotly.graph_objects as go
import yfinance as yf

# --- 1. Page Configuration ---
st.set_page_config(
    page_title="AI Autotrading Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. Secret & Environment Management ---
def load_api_keys():
    """Loads keys from secrets.toml or environment variables."""
    keys = {"FINNHUB": "", "POLYGON": "", "BENZINGA": ""}
    
    # Try loading from Streamlit Secrets first
    if os.path.exists(".streamlit/secrets.toml"):
        try:
            keys["FINNHUB"] = st.secrets.get("FINNHUB_API_KEY", "")
            keys["POLYGON"] = st.secrets.get("POLYGON_API_KEY", "")
            keys["BENZINGA"] = st.secrets.get("BENZINGA_API_KEY", "")
        except Exception:
            pass

    # Fallback to Environment Variables
    if not keys["FINNHUB"]: keys["FINNHUB"] = os.getenv("FINNHUB_API_KEY", "")
    if not keys["POLYGON"]: keys["POLYGON"] = os.getenv("POLYGON_API_KEY", "")
    if not keys["BENZINGA"]: keys["BENZINGA"] = os.getenv("BENZINGA_API_KEY", "")
        
    return keys

# --- 3. Sidebar Configuration ---
st.sidebar.title("⚙️ Configuration")
st.sidebar.markdown("### API Keys")
st.sidebar.info("Keys auto-loaded from `.streamlit/secrets.toml` if present.")

api_keys = load_api_keys()

finnhub_key = st.sidebar.text_input("Finnhub API Key", value=api_keys["FINNHUB"], type="password")
polygon_key = st.sidebar.text_input("Polygon API Key", value=api_keys["POLYGON"], type="password")
benzinga_key = st.sidebar.text_input("Benzinga API Key", value=api_keys["BENZINGA"], type="password")

# Set Environment Variables
if finnhub_key: os.environ["FINNHUB_API_KEY"] = finnhub_key
if polygon_key: os.environ["POLYGON_API_KEY"] = polygon_key
if benzinga_key: os.environ["BENZINGA_API_KEY"] = benzinga_key
os.environ["OPENAI_API_KEY"] = "sk-dummy-key-for-local"

st.sidebar.markdown("---")
st.sidebar.markdown("### 🤖 Local Models")
st.sidebar.success("✅ **Brain:** Qwen3 32B")
st.sidebar.success("✅ **Researcher:** Llama 3.3 70B")
st.sidebar.success("✅ **Coder:** Qwen3-Coder 30B")
st.sidebar.caption("Ensure Ollama is running.")

# --- 4. Main Dashboard UI ---
st.title("🚀 AI Autonomous Trading Signal")
st.markdown("Enter any ticker to analyze (e.g., NVDA, TSLA, BTC-USD).")

# Input Section (Search Bar Restored)
col1, col2 = st.columns([3, 1])
with col1:
    ticker = st.text_input("Enter Ticker Symbol", value="NVDA").upper()
with col2:
    st.write("") 
    st.write("")
    analyze_btn = st.button("🔍 Generate Signal", type="primary", use_container_width=True)

# --- 5. Analysis Logic ---
if analyze_btn:
    if not ticker:
        st.warning("⚠️ Please enter a ticker symbol.")
    elif not finnhub_key:
        st.error("⚠️ **Missing API Key:** Please enter your Finnhub API Key in the sidebar.")
    else:
        try:
            with st.spinner(f"🤖 **Agents are researching {ticker}...**\n\n- Fetching news from APIs\n- Filtering noise (Llama 3.3 70B)\n- Calculating math (Qwen3 32B)"):
                
                from tradingagents.default_config import DEFAULT_CONFIG
                from tradingagents.graph.trading_graph import TradingAgentsGraph

                # Configure Agents
                config = DEFAULT_CONFIG.copy()
                config["llm_provider"] = "ollama"
                config["base_url"] = "http://localhost:11434"
                
                # Model Assignment
                config["deep_think_llm"] = "qwen3:32b"
                config["quick_think_llm"] = "llama3.3:70b"
                config["coder_llm"] = "qwen3-coder:30b"
                
                # --- CRITICAL FIXES ---
                config["online_tools"] = False      # Disables Reddit & Buggy Tools
                config["max_debate_rounds"] = 1
                config["enable_risk_management"] = True

                # Run Agent
                ta = TradingAgentsGraph(debug=False, config=config)
                _, decision = ta.propagate(ticker, date.today().strftime("%Y-%m-%d"))

                # --- 6. Display Results ---
                st.success("✅ **Analysis Complete!**")
                
                signal_text = "HOLD"
                confidence_val = 0
                reasoning_text = "No reasoning provided."
                
                if isinstance(decision, dict):
                    signal_text = decision.get('decision', 'HOLD')
                    confidence_val = decision.get('confidence', 0)
                    reasoning_text = decision.get('reasoning', 'No reasoning provided.')
                    risk_info = decision.get('risk_management', 'N/A')
                else:
                    reasoning_text = str(decision)

                # Signal Card
                st.subheader("🎯 Final Trading Signal")
                color_map = {"BUY": "#2ecc71", "SELL": "#e74c3c", "HOLD": "#95a5a6"}
                border_color = color_map.get(signal_text, "#95a5a6")
                
                st.markdown(f"""
                <div style="background-color: #1e1e1e; padding: 25px; border-radius: 12px; border-left: 6px solid {border_color}; margin-bottom: 20px;">
                    <h2 style="color: {border_color}; margin:0; font-size: 2.5em;">{signal_text} {ticker}</h2>
                    <h4 style="color: #fff; margin: 10px 0;">Confidence: <span style="color: {border_color};">{confidence_val}%</span></h4>
                    <p style="color: #ccc; line-height: 1.6;">{reasoning_text}</p>
                    <hr style="border-color: #333;">
                    <small style="color: #777;">Risk: {risk_info}</small>
                </div>
                """, unsafe_allow_html=True)
                
                # Chart
                st.subheader("📊 Price Context (1 Month)")
                try:
                    data = yf.download(ticker, period="1mo", progress=False)
                    if not data.empty:
                        fig = go.Figure(data=[go.Candlestick(
                            x=data.index, open=data['Open'], high=data['High'],
                            low=data['Low'], close=data['Close']
                        )])
                        fig.update_layout(height=400, template="plotly_dark", margin=dict(l=0, r=0, t=0, b=0))
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.warning("Could not fetch price data.")
                except Exception:
                    st.warning("Chart unavailable.")

        except ModuleNotFoundError as e:
            st.error(f"❌ **Missing Library:** {e}")
            st.info("💡 **Fix:** Run `pip install tradingagents langchain-ollama streamlit plotly yfinance`")
        except Exception as e:
            st.error(f"❌ **Critical Error:** {str(e)}")
            st.info("💡 **Troubleshooting:**\n1. Ensure Ollama is running.\n2. Check models are pulled (`ollama list`).\n3. Verify API key.")

# Footer
st.markdown("---")
st.caption("Powered by Local LLMs (Ollama) • TradingAgents Framework")   