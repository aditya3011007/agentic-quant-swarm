# api.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import json
from main import run_research_stream, resume_research_stream

app = FastAPI(title="Quant Swarm API", description="Autonomous Financial Research Pod")

# Require the frontend to pass the thread_id
class ResearchRequest(BaseModel):
    ticker: str
    thread_id: str

class ResumeRequest(BaseModel):
    thread_id: str

@app.post("/api/research/stream")
async def research_stream(request: ResearchRequest):
    def event_generator():
        for event in run_research_stream(request.ticker.upper(), request.thread_id):
            yield f"data: {json.dumps(event)}\n\n"
    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.post("/api/research/resume")
async def resume_stream(request: ResumeRequest):
    def event_generator():
        for event in resume_research_stream(request.thread_id):
            yield f"data: {json.dumps(event)}\n\n"
    return StreamingResponse(event_generator(), media_type="text/event-stream")

    # api.py (Add to bottom)
from main import run_portfolio_stream

class PortfolioRequest(BaseModel):
    holdings: str
    risk: str
    thread_id: str

@app.post("/api/portfolio/stream")
async def portfolio_stream(request: PortfolioRequest):
    def event_generator():
        for event in run_portfolio_stream(request.holdings, request.risk, request.thread_id):
            yield f"data: {json.dumps(event)}\n\n"
    return StreamingResponse(event_generator(), media_type="text/event-stream")

    # api.py (Add to bottom)
from main import run_exit_stream

class ExitRequest(BaseModel):
    ticker: str
    entry_price: float
    thread_id: str

@app.post("/api/exit/stream")
async def exit_stream(request: ExitRequest):
    def event_generator():
        for event in run_exit_stream(request.ticker.upper(), request.entry_price, request.thread_id):
            yield f"data: {json.dumps(event)}\n\n"
    return StreamingResponse(event_generator(), media_type="text/event-stream")