# main.py
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver # <-- NEW
from state import FinancialResearchState
from agents import fundamental_analyst, sentiment_tracker, quant_developer, execute_backtest, portfolio_manager
import sqlite3 # <-- NEW

workflow = StateGraph(FinancialResearchState)
workflow.add_node("fundamental", fundamental_analyst)
workflow.add_node("sentiment", sentiment_tracker)
workflow.add_node("quant", quant_developer)
workflow.add_node("execute", execute_backtest)
workflow.add_node("manager", portfolio_manager)

workflow.set_entry_point("fundamental")
workflow.add_edge("fundamental", "sentiment") 
workflow.add_edge("sentiment", "quant")
workflow.add_edge("quant", "execute")
workflow.add_edge("execute", "manager")
workflow.add_edge("manager", END)

# --- NEW: Persistent Database & HITL Interrupt ---
conn = sqlite3.connect("swarm_state.db", check_same_thread=False)
memory = SqliteSaver(conn)

# Compile with the interrupt flag
# main.py (Middle section)

# 1. FIX: Remove the interrupt_before flag so it runs straight through
app = workflow.compile(checkpointer=memory)

def run_research_stream(ticker: str, thread_id: str):
    """Generator function that yields progress updates, then the final data."""
    initial_state = {"ticker": ticker, "news_headlines": []}
    config = {"configurable": {"thread_id": thread_id}} 
    
    # Stream the progress
    for output in app.stream(initial_state, config=config):
        for key, value in output.items():
            yield {"status": "processing", "node": key}
            
    # 2. FIX: Remove the interrupt check. Just grab the final state and send it!
    state = app.get_state(config)
    yield {"status": "complete", "data": state.values}

# ... (Keep your Portfolio graph code below this exactly as it is) ...

def resume_research_stream(thread_id: str):
    """Called when the user clicks 'Approve' to resume the paused graph."""
    config = {"configurable": {"thread_id": thread_id}} 
    
    # Resuming a graph requires passing 'None' as the input
    for output in app.stream(None, config=config):
        for key, value in output.items():
            yield {"status": "processing", "node": key}
            
    state = app.get_state(config)
    yield {"status": "complete", "data": state.values}

    # main.py (Add to bottom)
from state import PortfolioState
from agents import portfolio_quant, wealth_manager

# 1. Define the Portfolio Workflow
port_workflow = StateGraph(PortfolioState)
port_workflow.add_node("quant", portfolio_quant)
port_workflow.add_node("execute", execute_backtest) # Reusing your sandbox!
port_workflow.add_node("manager", wealth_manager)

port_workflow.set_entry_point("quant")
port_workflow.add_edge("quant", "execute")
port_workflow.add_edge("execute", "manager")
port_workflow.add_edge("manager", END)

port_app = port_workflow.compile(checkpointer=memory) # We can reuse the SQLite memory

def run_portfolio_stream(holdings: str, risk: str, thread_id: str):
    """Generator for the Portfolio Optimization feature."""
    initial_state = {"portfolio_holdings": holdings, "risk_tolerance": risk}
    config = {"configurable": {"thread_id": thread_id}} 
    
    for output in port_app.stream(initial_state, config=config):
        for key, value in output.items():
            yield {"status": "processing", "node": key}
            
    state = port_app.get_state(config)
    yield {"status": "complete", "data": state.values}

    # main.py (Add to bottom)
from state import ExitState
from agents import exit_quant, exit_manager

# Define the Exit Strategy Workflow
exit_workflow = StateGraph(ExitState)
exit_workflow.add_node("quant", exit_quant)
exit_workflow.add_node("execute", execute_backtest) # Reusing the sandbox!
exit_workflow.add_node("manager", exit_manager)

exit_workflow.set_entry_point("quant")
exit_workflow.add_edge("quant", "execute")
exit_workflow.add_edge("execute", "manager")
exit_workflow.add_edge("manager", END)

exit_app = exit_workflow.compile(checkpointer=memory)

def run_exit_stream(ticker: str, entry: float, thread_id: str):
    """Generator for the Exit Strategy feature."""
    initial_state = {"ticker": ticker, "entry_price": entry}
    config = {"configurable": {"thread_id": thread_id}} 
    
    for output in exit_app.stream(initial_state, config=config):
        for key, value in output.items():
            yield {"status": "processing", "node": key}
            
    state = exit_app.get_state(config)
    yield {"status": "complete", "data": state.values}