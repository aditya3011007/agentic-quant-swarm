# 🏦 Multi-Agent Wealth Management Platform

An autonomous, multi-agent AI system built with **LangGraph, FastAPI, and Streamlit**. This platform orchestrates specialized AI agents to perform quantitative research, portfolio optimization, and risk management. 

Instead of relying on LLM hallucination for mathematics, this system dynamically writes Python code and executes it securely in an ephemeral cloud microVM using the **E2B Sandbox**.

## 🚀 Key Features

* **Decoupled Architecture:** Asynchronous FastAPI backend communicating via Server-Sent Events (SSE) to a reactive Streamlit frontend.
* **Multi-Agent Orchestration (LangGraph):** Directed Acyclic Graphs (DAGs) route tasks between specialized personas (Fundamental Analysts, Sentiment Trackers, Quant Developers, and Wealth Managers).
* **Secure Remote Code Execution:** Agents write Monte Carlo simulations and portfolio optimization scripts, executing them in isolated cloud containers (E2B) rather than local environments.
* **Live Tool Calling:** Autonomous fetching of real-time market data (yfinance) and global news sentiment (Tavily).
* **Stateful Memory:** Uses SQLite checkpointer to persist agent state across the workflow lifecycle.

## 🏗️ System Architecture

The platform is divided into three distinct operational "Pods", served via a unified API gateway:

1. **Research Pod:** Ingests SEC filings and news, writes backtesting code, and outputs a Buy/Hold/Sell memo.
2. **Portfolio Pod:** Evaluates user holdings and risk tolerance, calculates optimal asset allocation, and generates a rebalancing strategy.
3. **Risk Pod:** Calculates dynamic trailing stop-losses and profit-taking targets based on entry price and current volatility.

## 🛠️ Tech Stack

* **Orchestration:** LangGraph, LangChain
* **LLM Engine:** Groq (Llama-3.3-70b-versatile)
* **Execution Environment:** E2B Code Interpreter Sandbox
* **Backend:** FastAPI, Uvicorn, SQLite
* **Frontend:** Streamlit, Requests (SSE streaming)
* **APIs:** yfinance, Tavily Search

## 💻 Local Installation & Setup

**1. Clone the repository and navigate to the directory**
```bash
git clone [https://github.com/yourusername/agentic-quant-swarm.git](https://github.com/yourusername/agentic-quant-swarm.git)
cd agentic-quant-swarm
