# Project Handoff

## 1. Project Goal
Build a single-textbook AI learning assistant with a stable MVP path:
- Upload textbook files (`pdf`, `txt`, `docx`)
- Parse text to local storage
- Build vector index (RAG knowledge base)
- Answer questions with citations
- Generate chapter summary and review outline

## 2. What Has Been Completed
- Initialized backend project structure with FastAPI
- Added health API: `GET /api/v1/health`
- Added upload API: `POST /api/v1/textbook/upload`
- Implemented auto parsing after upload:
  - `txt` / `pdf` / `docx` unified text extraction
  - Save parsed text to `data/parsed/*.parsed.txt`
- Added index API: `POST /api/v1/textbook/index/build`
  - Chunk parsed text and persist vectors to Chroma
- Added retrieval API: `POST /api/v1/textbook/retrieval/search`
  - Retrieve top-k chunks by semantic similarity
- Added QA API: `POST /api/v1/textbook/qa/ask`
  - Retrieve relevant chunks then generate answer with citations
  - Default LLM provider is Zhipu GLM-4, with OpenAI-compatible fallback config
- Added chapter summary API: `POST /api/v1/textbook/summary/chapter`
  - Summarize parsed text with optional chapter hint focus
- Added outline API: `POST /api/v1/textbook/outline/chapter`
  - Generate structured review outline from parsed text
- Added unified assistant API: `POST /api/v1/textbook/assistant/run`
  - Dispatches `qa` / `summary` / `outline` in one endpoint
- Added evaluation API: `POST /api/v1/textbook/eval/run`
  - Computes retrieval hit rate and optional answer hit rate by keyword rules
- Added `.env` config and requirements pinning
- Verified end-to-end upload + parse with `demo_textbook.txt`

## 3. Current Progress
- Stage: evaluation stage complete
- Status: Service is runnable, parse/index/retrieve/qa/summary/outline/eval pipeline is implemented
- Next immediate task: key rotation and production secrets manager workflow

## 4. Key Files
- `app/main.py`
- `app/api/health.py`
- `app/api/upload.py`
- `app/api/index.py`
- `app/api/retrieval.py`
- `app/api/qa.py`
- `app/api/summary.py`
- `app/api/outline.py`
- `app/api/assistant.py`
- `app/api/eval.py`
- `app/services/document_parser.py`
- `app/rag/index_builder.py`
- `app/rag/retriever.py`
- `app/rag/qa_service.py`
- `app/rag/summary_service.py`
- `app/rag/outline_service.py`
- `app/rag/llm_provider.py`
- `app/services/eval_runner.py`
- `app/core/config.py`

## 5. Suggested Next Steps
1. Add key rotation and production secrets manager workflow
2. Add lightweight UI page for demo and resume screenshots
3. Add async job mode for large textbook indexing
4. Add migration from deprecated langchain classes

## 6. Quick Run Commands
```powershell
(C:\conda\shell\condabin\conda-hook.ps1) ; (conda activate agent_env) ; Set-Location "e:\AGENT_DEMO\textbook_ai_tutor"
python -m uvicorn app.main:app --reload
```

Docs: `http://127.0.0.1:8000/docs`
