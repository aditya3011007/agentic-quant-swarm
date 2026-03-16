# state.py
from typing import TypedDict, List, Dict, Optional
import operator
from typing import Annotated

class FinancialResearchState(TypedDict):
    ticker: str
    
    # We use Annotated with operator.add so lists append rather than overwrite
    news_headlines: Annotated[List[str], operator.add]
    financial_metrics: Dict[str, float]
    
    fundamental_summary: str
    sentiment_summary: str
    
    # Placeholders for future steps
    quant_code: Optional[str]
    investment_memo: Optional[str]

    quant_code: Optional[str]
    backtest_results: Optional[str]
    investment_memo: Optional[str]

    # state.py (Add to bottom)
# state.py (Bottom section)
class PortfolioState(TypedDict):
    portfolio_holdings: str       
    risk_tolerance: str           
    quant_code: Optional[str]        # FIX: Changed from optimization_code
    backtest_results: Optional[str]  # FIX: Changed from sandbox_results
    allocation_memo: Optional[str]

# state.py (Add to bottom)
class ExitState(TypedDict):
    ticker: str
    entry_price: float
    quant_code: Optional[str]        # Reusing the E2B pipeline schema again!
    backtest_results: Optional[str]
    exit_memo: Optional[str]