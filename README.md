# Textbook AI Tutor (MVP)

A minimal and stable starter project for your "single-textbook learning assistant".

## 1. Quick start

```bash
cd textbook_ai_tutor
C:/conda/envs/agent_env/python.exe -m pip install -r requirements.txt
copy .env.example .env
C:/conda/envs/agent_env/python.exe -m uvicorn app.main:app --reload
```

Open docs at: http://127.0.0.1:8000/docs
Open demo at: http://127.0.0.1:8000/demo

## 1.1 Step 1: Docker deployment (recommended)

### A) One-time setup

1. Install Docker Desktop (Windows) or Docker Engine + Compose plugin (Linux).
2. Ensure local embedding model exists at `../bge-small-zh-v1.5` relative to project root.
3. Create env file:

```bash
copy .env.example .env
```

4. Edit `.env` and fill at least:

- `ZHIPU_API_KEY`
- (optional) `LLM_PROVIDER`, `MODEL_NAME`

### B) Start with one command (Windows PowerShell)

```powershell
cd textbook_ai_tutor
powershell -ExecutionPolicy Bypass -File .\scripts\deploy_docker.ps1 -Build
```

Script behavior:

- Builds image
- Starts container with `docker compose up -d`
- Checks health endpoint `/api/v1/health`

### C) Manual commands (cross-platform)

```bash
cd textbook_ai_tutor
docker compose build
docker compose up -d
docker compose ps
```

Health check:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Expected response:

```json
{"status":"ok","env":"dev"}
```

### D) URLs

- Demo: http://127.0.0.1:8000/demo
- Docs: http://127.0.0.1:8000/docs

### E) Common ops

```bash
# View logs
docker compose logs -f

# Restart
docker compose restart

# Stop and remove container
docker compose down
```

### F) Notes

- `docker-compose.yml` mounts `./data` to keep uploads/parsed/vectorstore persistent.
- Local embedding model is mounted read-only from `../bge-small-zh-v1.5` to `/models/bge-small-zh-v1.5`.
- If your model path differs, update the second `volumes` entry in `docker-compose.yml`.

## 2. Current APIs

- `GET /` root info
- `GET /demo` GPT-style web demo page
- `GET /api/v1/health` health check
- `POST /api/v1/textbook/upload` upload `.pdf` / `.txt` / `.docx`, then auto-parse text to `data/parsed/`
- `POST /api/v1/textbook/index/build` build vector index from parsed text file
- `POST /api/v1/textbook/retrieval/search` retrieve top-k relevant chunks from vector index
- `POST /api/v1/textbook/qa/ask` answer question with RAG context and citations
- `POST /api/v1/textbook/summary/chapter` generate chapter-focused summary from parsed text
- `POST /api/v1/textbook/outline/chapter` generate chapter review outline
- `POST /api/v1/textbook/assistant/run` unified dispatcher for `qa` / `summary` / `outline`
- `POST /api/v1/textbook/eval/run` run retrieval/qa quality evaluation

Request example:

```json
{
	"parsed_filename": "demo_textbook.parsed.txt",
	"parsed_path": "data/parsed/demo_textbook.parsed.txt",
	"reset_collection": true,
	"chunk_size": 500,
	"chunk_overlap": 100
}
```

Index build note:

- You can provide either `parsed_filename` or `parsed_path`.
- `parsed_path` can be copied directly from upload response.

Note: local embedding model defaults to `../bge-small-zh-v1.5`. You can override with `EMBEDDING_LOCAL_MODEL_DIR` in `.env`.

Retrieval request example:

```json
{
	"collection_name": "textbook_demo_textbook_parsed",
	"query": "第一章讲了什么",
	"top_k": 3
}
```

Retrieval result note:

- `distance`: lower is better (more relevant)
- `similarity`: normalized score in (0, 1], higher is better

QA request example:

```json
{
	"collection_name": "textbook_demo_textbook_parsed",
	"question": "第一章主要讲了什么？",
	"top_k": 3
}
```

Chapter summary request example:

```json
{
	"parsed_filename": "demo_textbook.parsed.txt",
	"chapter_hint": "第一章",
	"max_summary_words": 200
}
```

Chapter outline request example:

```json
{
	"parsed_filename": "demo_textbook.parsed.txt",
	"chapter_hint": "第一章",
	"max_outline_words": 260
}
```

Unified assistant request example:

```json
{
	"task_type": "qa",
	"collection_name": "textbook_demo_textbook_parsed",
	"question": "第一章主要讲了什么？",
	"top_k": 3
}
```

Evaluation request example:

```json
{
	"collection_name": "textbook_demo_textbook_parsed",
	"top_k": 3,
	"run_qa": true,
	"cases": [
		{
			"question": "第一章主要讲了什么？",
			"expected_retrieval_keywords": ["关系模型"],
			"expected_answer_keywords": ["关系模型"]
		}
	]
}
```

LLM config notes:

- Default provider is `zhipu` (GLM-4). Set `ZHIPU_API_KEY` in `.env`.
- You can switch to OpenAI-compatible provider with `LLM_PROVIDER=openai_compatible`, and set `OPENAI_API_KEY` + `OPENAI_BASE_URL`.

## 3. Next step

- Add key rotation and production secrets manager workflow
