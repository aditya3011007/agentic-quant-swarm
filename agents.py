# agents.py
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from state import FinancialResearchState
from tools import get_financial_metrics, news_tool
from e2b_code_interpreter import Sandbox
import re

load_dotenv()

# Initialize our fast LLM
llm = ChatGroq(temperature=0, model_name="llama-3.3-70b-versatile")
def fundamental_analyst(state: FinancialResearchState):
    ticker = state["ticker"]
    print(f"--- Fundamental Analyst investigating {ticker} ---")
    
    # 1. Use the tool to get data
    metrics = get_financial_metrics(ticker)
    
    # 2. Ask LLM to synthesize
    prompt = f"Analyze these metrics for {ticker}: {metrics}. Keep it under 3 sentences."
    response = llm.invoke([SystemMessage(content="You are a strict fundamental analyst."), 
                           HumanMessage(content=prompt)])
    
    # 3. Return the exact keys to update in the state
    return {"financial_metrics": metrics, "fundamental_summary": response.content}

def sentiment_tracker(state: FinancialResearchState):
    ticker = state["ticker"]
    print(f"--- Sentiment Tracker reading news for {ticker} ---")
    
    # 1. Use Tavily tool to search recent news
    query = f"Latest financial news and market sentiment for {ticker} stock"
    news_results = news_tool.invoke({"query": query})
    
    # Defensive programming: Gracefully handle strings, lists of dicts, or flat lists
    if isinstance(news_results, str):
        headlines = [news_results]
    elif isinstance(news_results, list):
        # Extract 'content' if it's a dict, otherwise safely convert the item to a string
        headlines = [
            item.get('content', str(item)) if isinstance(item, dict) else str(item) 
            for item in news_results
        ]
    else:
        # Fallback for completely unexpected types (like a Pydantic model)
        headlines = [str(news_results)]
    
    # 2. Ask LLM to synthesize sentiment
    prompt = f"Based on this news: {headlines}, what is the current market sentiment for {ticker}? Keep it brief."
    response = llm.invoke([SystemMessage(content="You are a market sentiment analyst."), 
                           HumanMessage(content=prompt)])
    
    # 3. Return updated state
    return {"news_headlines": headlines, "sentiment_summary": response.content}

def quant_developer(state: FinancialResearchState):
    print(f"--- Quant Developer writing backtest code for {state['ticker']} ---")
    
    prompt = f"""
    You are a quantitative developer. Based on this data for {state['ticker']}:
    Fundamentals: {state['fundamental_summary']}
    Sentiment: {state['sentiment_summary']}
    
    Write a Python script using standard libraries (math, random) that simulates the expected 
    portfolio value of a $10,000 investment over 12 months. 
    Print the final expected value and a brief 1-sentence explanation of the projection.
    
    Return ONLY the raw Python code. Do not use markdown blocks (```python). Just the code.
    """
    
    response = llm.invoke([SystemMessage(content="You write clean, executable Python code without markdown formatting."), 
                           HumanMessage(content=prompt)])
    
    # Strip out markdown just in case the LLM disobeys the prompt
    clean_code = response.content.replace("```python", "").replace("```", "").strip()
    
    return {"quant_code": clean_code}

def execute_backtest(state: FinancialResearchState):
    print(f"--- Executing code in E2B Sandbox ---")
    code_to_run = state["quant_code"]
    
    try:
        with Sandbox.create() as sandbox:
            execution = sandbox.run_code(code_to_run)
            
            if execution.error:
                results = f"Execution Error: {execution.error.name} - {execution.error.value}"
            else:
                # FIX: Capture the actual print() statements from the standard out logs
                stdout_logs = "\n".join(execution.logs.stdout) if execution.logs.stdout else ""
                
                # Capture cell returns just in case
                cell_results = "\n".join([r.text for r in execution.results]) if execution.results else ""
                
                results = stdout_logs + "\n" + cell_results
                if not results.strip():
                    results = "Code executed successfully but returned no print output."
                    
    except Exception as e:
        results = f"Sandbox execution failed: {str(e)}"
        
    return {"backtest_results": results.strip()}

def portfolio_manager(state: FinancialResearchState):
    ticker = state["ticker"]
    print(f"--- Portfolio Manager drafting memo for {ticker} ---")
    
    prompt = f"""
    You are a Hedge Fund Portfolio Manager. Write a concise, 2-paragraph investment memo for {ticker}.
    
    Fundamentals: {state['fundamental_summary']}
    Sentiment: {state['sentiment_summary']}
    Quant Backtest Results: {state['backtest_results']}
    
    Synthesize this data into a final recommendation (Buy, Hold, or Sell). 
    Do not hallucinate numbers—rely strictly on the provided summaries and backtest results.
    """
    
    response = llm.invoke([SystemMessage(content="You are an expert financial writer."), 
                           HumanMessage(content=prompt)])
    
    return {"investment_memo": response.content}

    # agents.py (Add to bottom)
from state import PortfolioState

def portfolio_quant(state: PortfolioState):
    print("--- Portfolio Quant drafting optimization code ---")
    prompt = f"""
    You are a quantitative portfolio manager. The client has the following portfolio: {state['portfolio_holdings']}
    Their risk tolerance is: {state['risk_tolerance']}
    
    CRITICAL RULE: If the portfolio_holdings input does not contain actual stock tickers or financial assets (e.g., if it just says "hi" or gibberish), DO NOT write any Python code. Instead, just return a print statement saying: print("ERROR: Invalid portfolio data provided.")
    
    Otherwise, write a Python script that calculates a hypothetical rebalanced portfolio...
    """
    response = llm.invoke([SystemMessage(content="You write clean Python code without markdown."), 
                           HumanMessage(content=prompt)])
    
    clean_code = response.content.replace("```python", "").replace("```", "").strip()
    return {"quant_code": clean_code} # We map this to quant_code so we can reuse your E2B function!

def wealth_manager(state: PortfolioState):
    print("--- Wealth Manager drafting allocation memo ---")
    prompt = f"""
    You are a Wealth Manager. Write a concise 2-paragraph reallocation memo for the client.
    
    Current Holdings: {state['portfolio_holdings']}
    Risk Tolerance: {state['risk_tolerance']}
    Quant Optimization Math: {state['backtest_results']}
    
    Provide actionable advice on what to buy/sell to achieve the target weights calculated by the Quant.
    """
    response = llm.invoke([SystemMessage(content="You are an expert wealth manager."), 
                           HumanMessage(content=prompt)])
    return {"allocation_memo": response.content}

    # agents.py (Add to bottom)
from state import ExitState

def exit_quant(state: ExitState):
    print(f"--- Exit Quant drafting risk math for {state['ticker']} ---")
    prompt = f"""
    You are a quantitative risk manager. The client holds {state['ticker']} with an entry price of ${state['entry_price']}.
    
    Write a Python script that calculates:
    1. A 10% trailing stop-loss price based on a hypothetical current market price (just use a mock current price 15% higher than entry for the simulation).
    2. A 20% profit-taking target price based on the entry.
    
    Print the suggested exit prices clearly. Return ONLY the raw Python code.
    """
    response = llm.invoke([SystemMessage(content="You write clean Python code without markdown."), 
                           HumanMessage(content=prompt)])
    
    clean_code = response.content.replace("```python", "").replace("```", "").strip()
    return {"quant_code": clean_code}

def exit_manager(state: ExitState):
    print("--- Exit Manager drafting strategy memo ---")
    prompt = f"""
    You are a Risk Manager. Write a concise 2-paragraph exit strategy memo for {state['ticker']}.
    The client's entry price was ${state['entry_price']}.
    
    Quant Risk Math: {state['backtest_results']}
    
    Provide actionable advice on where to set stop-losses and limit orders to protect their capital and lock in profits.
    """
    response = llm.invoke([SystemMessage(content="You are an expert risk manager."), 
                           HumanMessage(content=prompt)])
    return {"exit_memo": response.content}