# app.py
import streamlit as st
import requests
import json
import uuid

st.set_page_config(page_title="Agentic Wealth Platform", page_icon="🏦", layout="wide")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

st.title("🏦 Multi-Agent Wealth Management Platform")

# Create the Tabs
tab1, tab2, tab3 = st.tabs(["📈 Single Stock Research", "⚖️ Portfolio Optimization", "🛡️ Exit Strategist"])
# ==========================================
# TAB 1: YOUR EXISTING RESEARCH FEATURE
# ==========================================
with tab1:
    st.markdown("Run a deep-dive analysis on a single equity.")
    col_input, col_btn = st.columns([3, 1])
    with col_input:
        ticker = st.text_input("Ticker Symbol", value="NVDA", key="t1_ticker")
    with col_btn:
        run_research = st.button("Deploy Research Swarm", type="primary", key="t1_btn")

    if run_research:
        with st.status(f"Deploying Swarm for {ticker.upper()}...", expanded=True) as status:
            response = requests.post("http://localhost:8000/api/research/stream", 
                                     json={"ticker": ticker, "thread_id": st.session_state.thread_id}, stream=True)
            
            final_data = None
            for line in response.iter_lines():
                if line:
                    decoded = line.decode('utf-8')
                    if decoded.startswith("data: "):
                        event = json.loads(decoded[6:])
                        if event["status"] == "processing":
                            st.write(f"✅ Finished {event['node']}")
                        elif event["status"] == "complete":
                            final_data = event["data"]
                            status.update(label="✅ Research Complete", state="complete", expanded=False)

        if final_data:
            st.info(final_data.get("investment_memo", ""))
            with st.expander("View Code & Sandbox Logs"):
                st.code(final_data.get("quant_code", ""), language="python")
                st.code(final_data.get("backtest_results", ""), language="bash")

# ==========================================
# TAB 2: THE NEW PORTFOLIO OPTIMIZER
# ==========================================
with tab2:
    st.markdown("Rebalance your current holdings based on risk tolerance.")
    
    port_holdings = st.text_area("Current Holdings", value="AAPL: 50%, MSFT: 30%, TSLA: 20%")
    port_risk = st.selectbox("Risk Tolerance", ["Conservative", "Moderate", "Aggressive"], index=1)
    run_portfolio = st.button("Deploy Portfolio Swarm", type="primary", key="t2_btn")

    if run_portfolio:
        # NEW: Basic frontend input validation
        if len(port_holdings) < 5 or ":" not in port_holdings:
            st.warning("⚠️ Please enter valid portfolio holdings (e.g., AAPL: 50%, MSFT: 50%)")
        else:
            with st.status(f"Optimizing Portfolio...", expanded=True) as status:
                # Call the NEW endpoint
                response = requests.post("http://localhost:8000/api/portfolio/stream", 
                                         json={"holdings": port_holdings, "risk": port_risk, "thread_id": st.session_state.thread_id}, stream=True)
                
                final_port_data = None
                for line in response.iter_lines():
                    if line:
                        decoded = line.decode('utf-8')
                        if decoded.startswith("data: "):
                            event = json.loads(decoded[6:])
                            if event["status"] == "processing":
                                st.write(f"✅ Finished {event['node']}")
                            elif event["status"] == "complete":
                                final_port_data = event["data"]
                                status.update(label="✅ Optimization Complete", state="complete", expanded=False)

            if final_port_data:
                st.subheader("Wealth Manager Allocation Memo")
                st.info(final_port_data.get("allocation_memo", ""))
                
                with st.expander("View Quant Math & Sandbox Logs"):
                    st.code(final_port_data.get("quant_code", ""), language="python")
                    st.code(final_port_data.get("backtest_results", ""), language="bash")
# ==========================================
# TAB 3: THE EXIT STRATEGIST
# ==========================================
with tab3:
    st.markdown("Calculate dynamic stop-losses and profit targets for an existing position.")
    
    col_tck, col_prc = st.columns(2)
    with col_tck:
        exit_ticker = st.text_input("Ticker Symbol", value="AMD", key="t3_ticker")
    with col_prc:
        exit_price = st.number_input("Your Entry Price ($)", value=150.00, key="t3_price")
        
    run_exit = st.button("Deploy Risk Swarm", type="primary", key="t3_btn")

    if run_exit:
        with st.status(f"Calculating Exit Strategy for {exit_ticker.upper()}...", expanded=True) as status:
            response = requests.post("http://localhost:8000/api/exit/stream", 
                                     json={"ticker": exit_ticker, "entry_price": exit_price, "thread_id": st.session_state.thread_id}, stream=True)
            
            final_exit_data = None
            for line in response.iter_lines():
                if line:
                    decoded = line.decode('utf-8')
                    if decoded.startswith("data: "):
                        event = json.loads(decoded[6:])
                        if event["status"] == "processing":
                            st.write(f"✅ Finished {event['node']}")
                        elif event["status"] == "complete":
                            final_exit_data = event["data"]
                            status.update(label="✅ Strategy Complete", state="complete", expanded=False)

        if final_exit_data:
            st.subheader("Risk Manager Memo")
            st.info(final_exit_data.get("exit_memo", ""))
            
            with st.expander("View Risk Math & Execution Logs"):
                st.code(final_exit_data.get("quant_code", ""), language="python")
                st.code(final_exit_data.get("backtest_results", ""), language="bash")