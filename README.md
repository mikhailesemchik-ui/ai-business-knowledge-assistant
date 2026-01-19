# AI Business Knowledge Assistant

A RAG (Retrieval-Augmented Generation) based AI assistant for internal business documents. Upload company documents and ask questions to get AI-powered answers with source citations.

---

## 🌐 Demo

- **Frontend**: [https://marvelous-quietude-production-4597.up.railway.app](https://marvelous-quietude-production-4597.up.railway.app)
- **Backend API**: [https://ai-business-knowledge-assistant-production.up.railway.app](https://ai-business-knowledge-assistant-production.up.railway.app)
- **API Documentation**: [https://ai-business-knowledge-assistant-production.up.railway.app/docs](https://ai-business-knowledge-assistant-production.up.railway.app/docs)

---

## 📸 Screenshots

| | |
|:--:|:--:|
| ![Dashboard](docs/images/dashboard.png) | ![Q&A Chat](docs/images/qa-chat.png) |
| *Dashboard with stats and recent Q&A* | *AI-powered Q&A with source citations* |
| ![Upload](docs/images/upload.png) | ![Knowledge Base](docs/images/knowledge-base.png) |
| *Drag-and-drop document upload* | *Document library with search and filters* |

<details>
<summary>More screenshots</summary>

![Settings](docs/images/settings.png)

*Configure AI response settings and manage data*

</details>

---

## ✨ Features

- **Document Management**: Upload and manage PDF, DOCX, TXT, and Markdown files with automatic text extraction and chunking
- **AI-Powered Q&A**: RAG-based question answering with OpenAI GPT models and source citations
- **Chat Sessions**: Persistent conversation history with session management
- **Knowledge Base**: Browse, search, and manage uploaded documents
- **Vector Search**: Semantic search using ChromaDB for relevant document retrieval

---

## 🛠️ Tech Stack

**Backend**: FastAPI, LangChain, OpenAI API, ChromaDB, SQLite, Pydantic
**Frontend**: React 19, TypeScript, Vite, TanStack Query, TailwindCSS
**Infrastructure**: Docker, Railway, Nginx, Uvicorn

---

## 📁 Project Structure

```
ai-business-knowledge-assistant/
├── app/                          # Backend (FastAPI)
│   ├── core/                     # Business logic (LLM, RAG)
│   ├── routers/                  # API endpoints (chat, docs, qa, system)
│   ├── storage/                  # Data persistence
│   ├── parsers/                  # Document parsers
│   └── main.py                   # Application entry point
├── frontend/                     # Frontend (React + Vite)
│   ├── src/
│   │   ├── api/                 # API client
│   │   ├── components/          # UI components
│   │   ├── pages/               # Page components
│   │   └── main.tsx             # React entry point
│   ├── Dockerfile
│   └── nginx.conf
├── data/                         # Data storage (gitignored)
├── Dockerfile                    # Backend Docker image
├── docker-compose.yml
└── .env.example
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.13+
- Node.js 20+
- Docker & Docker Compose (optional)
- OpenAI API Key

### Option 1: Docker Compose (Recommended)

```bash
# Clone repository
git clone https://github.com/mikhailesemchik-ui/ai-business-knowledge-assistant.git
cd ai-business-knowledge-assistant

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run services
docker compose up --build
# Alternative (older Docker versions):
# docker-compose up --build

# Access application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs

# Note: Vite dev server (Option 2) runs on port 5173
# Docker serves frontend via Nginx on port 3000
```

### Option 2: Manual Setup

**Backend:**
```bash
# Install UV package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run backend
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Available at http://localhost:8000
```

**Frontend:**
```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.development

# Run frontend
npm run dev

# Available at http://localhost:5173
```

---

## 🔧 Environment Variables

### Backend (.env)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | OpenAI API key for GPT models | - | ✅ Yes |
| `DATABASE_URL` | SQLite database path | `sqlite:///./data/app.db` | No |
| `CHROMA_PERSIST_DIRECTORY` | ChromaDB storage directory | `./data/chroma` | No |
| `ALLOWED_ORIGINS` | CORS allowed origins (comma-separated) | `http://localhost:5173` | No |
| `APP_ENV` | Application environment | `production` | No |
| `DEBUG` | Enable debug mode | `false` | No |
| `HOST` | Server host | `0.0.0.0` | No |
| `PORT` | Server port | `8000` | No |

**Example:**
```bash
OPENAI_API_KEY=sk-your-actual-key-here
DATABASE_URL=sqlite:///./data/app.db
CHROMA_PERSIST_DIRECTORY=./data/chroma
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
APP_ENV=development
DEBUG=true
```

### Frontend (.env.development)

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `VITE_API_BASE_URL` | Backend API base URL | `http://localhost:8000` | ✅ Yes |
| `VITE_API_TIMEOUT` | API request timeout (ms) | `30000` | No |

**Example:**
```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
```

---

## 🧪 Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=app --cov-report=html

# Code formatting
uv run ruff format .

# Linting
uv run ruff check .
```

---

## ☁️ Railway Deployment

The application is deployed on Railway with two separate services:

**Backend Service:**
- Dockerfile: `/Dockerfile`
- Health Check: `/health`
- Persistent Volume: Mounted at `/app/data` for database and Chroma storage
- Environment: `OPENAI_API_KEY`, `DATABASE_URL`, `CHROMA_PERSIST_DIRECTORY`, `ALLOWED_ORIGINS`

**Frontend Service:**
- Dockerfile: `frontend/Dockerfile`
- Health Check: `/`
- Build Args: `VITE_API_BASE_URL`, `VITE_API_TIMEOUT`

**Deployment:**
1. Create Railway project and connect GitHub repository
2. Deploy backend service with environment variables and volume
3. Deploy frontend service with `VITE_API_BASE_URL` pointing to backend
4. Update backend `ALLOWED_ORIGINS` with frontend URL

**Note**: Vite environment variables must be set before build (using `ARG` in Dockerfile).

---

## 🔍 Troubleshooting

**Missing API Key Error:**
```bash
# Ensure .env contains OPENAI_API_KEY
OPENAI_API_KEY=sk-your-actual-key
```

**CORS Errors:**
```bash
# Add frontend URL to backend ALLOWED_ORIGINS
ALLOWED_ORIGINS=http://localhost:5173,https://your-frontend-url.railway.app
```

**Frontend "Loading..." Forever:**
- Check browser console for network errors
- Verify `VITE_API_BASE_URL` is set correctly
- For Railway: ensure it's a build variable (not runtime)
- Clear browser cache (Ctrl+Shift+R)

**Railway Health Check Failures:**
- Backend health check path: `/health`
- Frontend health check path: `/`
- Ensure backend binds to `0.0.0.0:8000`

---

## 📝 API Documentation

Interactive API documentation available at:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

**Key Endpoints:**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/v1/docs` | GET | List documents |
| `/api/v1/docs/upload` | POST | Upload document |
| `/api/v1/docs/{doc_id}` | DELETE | Delete document |
| `/api/v1/qa/ask` | POST | Ask question |
| `/api/v1/chat/sessions` | GET/POST | Manage chat sessions |
| `/api/v1/chat/sessions/{session_id}/messages` | GET/POST | Session messages |
| `/api/v1/system/storage` | GET | Storage statistics |

---

## 📧 Contact

- **GitHub**: [@mikhailesemchik-ui](https://github.com/mikhailesemchik-ui)
- **Repository**: [ai-business-knowledge-assistant](https://github.com/mikhailesemchik-ui/ai-business-knowledge-assistant)

---

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.
