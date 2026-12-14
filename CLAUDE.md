# RAG Agent: Business Q&A Chatbot

A customer-support chatbot that answers questions about one business, using its PDF documents.
This is a LEARNING project: the user types all the code themselves.

## How Claude should work here
- Explain the concept first, then show annotated snippets. The user types the code; Claude reviews and debugs.
- Do not create or edit files under `app/`, `ui/` or `tests/` unless the user explicitly asks.
- Ask permission before starting each step of the plan.
- Never read or print `.env` (it holds the API key). A hook enforces this.

## Stack
- Python 3.13, virtual environment in `.venv/`
- LLM: `claude-opus-5-5` through `langchain-anthropic` (do not set `temperature`; Opus 5.5 rejects it)
- LangChain 1.x + LangGraph (agent, subagents, middleware)
- Embeddings: HuggingFace `all-MiniLM-L6-v2` (local); vector DB: ChromaDB in `chroma_db/`
- MCP server: `app/mcp_server/server.py` (FastMCP)
- Backend: FastAPI (`app/api/main.py`); UI: Streamlit (`ui/streamlit_app.py`)
- All settings live in `app/config.py` (pydantic-settings)

## Commands
- Activate the venv: `.\.venv\Scripts\Activate.ps1`
- Ingest PDFs: `python -m app.ingestion.ingest`
- Run the API: `uvicorn app.api.main:app --reload`
- Run the UI: `streamlit run ui/streamlit_app.py`
- Run the tests: `pytest`
- Format the code: `ruff format .`

## Git
- One branch per step (`feature/step-N`), committed at the end of each step.