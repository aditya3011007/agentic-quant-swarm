# tools.py
import os
from dotenv import load_dotenv

# 1. Load environment variables FIRST before anything else
load_dotenv()

import yfinance as yf

# 2. Corrected import: It is TavilySearch, not TavilySearchResults
from langchain_tavily import TavilySearch

def get_financial_metrics(ticker: str) -> dict:
    """Fetches key financial metrics for a given ticker."""
    stock = yf.Ticker(ticker)
    info = stock.info
    return {
        "forwardPE": info.get("forwardPE", 0.0),
        "debtToEquity": info.get("debtToEquity", 0.0),
        "freeCashflow": info.get("freeCashflow", 0.0),
        "revenueGrowth": info.get("revenueGrowth", 0.0)
    }

# 3. Initialize the newly named tool
news_tool = TavilySearch(max_results=3)