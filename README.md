# AI Business Knowledge Assistant

A RAG-based AI assistant for internal business documents. Upload company documents and ask questions to get AI-powered answers with source citations.

---

## 🚀 Local Quickstart (Docker)

```bash
cp .env.example .env
# Set OPENAI_API_KEY in .env

docker compose up --build
```

- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

> No live demo is currently maintained. Run locally with Docker.

---

## 📸 Screenshots

<table>
  <tr>
    <td><img src="docs/images/dashboard.png" alt="Dashboard" width="480"/></td>
    <td><img src="docs/images/qa-chat.png" alt="Q&A Chat" width="480"/></td>
  </tr>
  <tr>
    <td align="center"><em>Dashboard with stats and recent Q&A</em></td>
    <td align="center"><em>AI-powered Q&A with source citations</em></td>
  </tr>
  <tr>
    <td><img src="docs/images/upload.png" alt="Upload Documents" width="480"/></td>
    <td><img src="docs/images/knowledge-base.png" alt="Knowledge Base" width="480"/></td>
  </tr>
  <tr>
    <td align="center"><em>Drag-and-drop document upload</em></td>
    <td align="center"><em>Document library with search and filters</em></td>
  </tr>
</table>

<details>
<summary>More screenshots</summary>

![Settings](docs/images/settings.png)

*Configure AI response settings and manage data*

</details>

---

## ✨ Features

- **Document Management** — Upload PDF, DOCX, TXT, Markdown with automatic chunking
- **AI-Powered Q&A** — RAG with OpenAI GPT models and source citations
- **Chat Sessions** — Persistent conversation history
- **Knowledge Base** — Browse, search, and manage documents
- **Vector Search** — Semantic search via ChromaDB

---

## 🛠️ Tech Stack

| Layer | Technologies |
|-------|-------------|
| **Backend** | FastAPI, LangChain, OpenAI API, ChromaDB, SQLite |
| **Frontend** | React 19, TypeScript, Vite, TailwindCSS |
| **Infrastructure** | Docker, Nginx, Uvicorn |

---

<details>
<summary><strong>📁 Project Structure</strong></summary>

```
ai-business-knowledge-assistant/
├── app/                          # Backend (FastAPI)
│   ├── core/                     # Business logic (LLM, RAG)
│   ├── routers/                  # API endpoints
│   ├── storage/                  # Data persistence
│   ├── parsers/                  # Document parsers
│   └── main.py                   # Entry point
├── frontend/                     # Frontend (React + Vite)
│   ├── src/
│   │   ├── api/                 # API client
│   │   ├── components/          # UI components
│   │   └── pages/               # Page components
│   ├── Dockerfile
│   └── nginx.conf
├── data/                         # Data storage (gitignored)
├── Dockerfile                    # Backend image
├── docker-compose.yml
└── .env.example
```

</details>

<details>
<summary><strong>🔧 Manual Setup (without Docker)</strong></summary>

### Prerequisites

- Python 3.13+
- Node.js 20+
- OpenAI API Key

### Backend

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync
cp .env.example .env
# Edit .env with your OPENAI_API_KEY
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.development
npm run dev
# Available at http://localhost:5173
```

</details>

<details>
<summary><strong>🔧 Environment Variables</strong></summary>

### Backend (.env)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | OpenAI API key | - | Yes |
| `ALLOWED_ORIGINS` | CORS origins | `http://localhost:5173` | No |
| `API_SECRET_KEY` | Auth for destructive endpoints | - | No |

> Data storage paths have sensible defaults (`./data/`). No configuration needed.

### Frontend (.env.development)

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend URL | `http://localhost:8000` |

</details>

<details>
<summary><strong>🧪 Testing</strong></summary>

```bash
uv run pytest                           # Run tests
uv run pytest --cov=app --cov-report=html  # With coverage
uv run ruff format .                    # Format code
uv run ruff check .                     # Lint
```

</details>

<details>
<summary><strong>📝 API Endpoints</strong></summary>

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/docs` | GET | List documents |
| `/api/v1/docs/upload` | POST | Upload document |
| `/api/v1/docs/{doc_id}` | DELETE | Delete document |
| `/api/v1/qa/ask` | POST | Ask question |
| `/api/v1/chat/sessions` | GET/POST | Manage sessions |
| `/api/v1/chat/sessions/{id}/messages` | GET/POST | Session messages |

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

</details>

<details>
<summary><strong>🔍 Troubleshooting</strong></summary>

**Missing API Key:**
```bash
# Ensure .env contains OPENAI_API_KEY
OPENAI_API_KEY=sk-your-key-here
```

**CORS Errors:**
```bash
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
```

**Frontend stuck on "Loading...":**
- Check browser console for errors
- Verify `VITE_API_BASE_URL` is correct
- Clear browser cache (Ctrl+Shift+R)

</details>

---

## 📧 Contact

- **GitHub**: [@mikhailesemchik-ui](https://github.com/mikhailesemchik-ui)

## 📄 License

MIT License — see [LICENSE](LICENSE) file.
