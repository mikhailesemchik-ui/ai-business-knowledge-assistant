1. Project Name

AI Business Knowledge Assistant
An intelligent assistant for internal company documents (RAG + LangChain + LangGraph).

2. Short Description

The service:

accepts company documents (policies, procedures, manuals, offers, FAQs, etc.),

indexes them into a vector store,

allows users to ask free-form questions,

responds strictly based on the content of the documents,

can simplify complex wording and generate concise summaries.

The goal is to reduce the time employees spend searching for information and to showcase your AI/Backend/DevOps skills as a clear, business-oriented product.

3. Core Features
3.1. Document Management

Document upload:

Supported formats: PDF, DOCX, TXT, Markdown (can start with one or two formats),

Endpoint: POST /docs/upload.

Document storage:

Save files on disk (data/docs/),

Save metadata (id, filename, upload date, size, type) in JSON or SQLite.

List documents:

Endpoint: GET /docs,

Returns a list of DocMeta objects.

3.2. Indexing and Search (RAG)

Automatic text parsing of uploaded documents.

Chunking text into segments with metadata (document name, section, page).

Adding text chunks into a vector store (Chroma/FAISS, etc.).

Endpoint: POST /ask:

Input: question text, optionally a list of doc_ids,

Pipeline:

Retrieve relevant fragments from the vector store,

Build a prompt with context,

Call the LLM,

Generate the final answer.

Output: answer text + list of used sources (doc_id + short snippet).

3.3. Answer Explanation / Simplification (Explainer)

Ability to get a “simplified explanation” on top of the answer.

Modes:

regular answer,

answer + simple explanation “for a beginner”.

Implementation:

Separate function/agent: explain_answer(answer, level="simple"),

mode option in the request:

mode="qa" — regular answer,

mode="qa+explain" — answer + “simple explanation” block.

3.4. Document Summaries (Summarizer)

Endpoint: GET /docs/{doc_id}/summary.

Logic:

Load the document text,

Optionally chunk it,

Generate a summary (short/medium/long),

Return a structured summary (headings, bullet points).

4. Advanced Features (for the extended version)
4.1. Multi-Agent Logic

Separate “roles”:

QAAgent — answers based on documents,

ExplainerAgent — simplifies and rephrases answers,

SummarizerAgent — generates document summaries,

(Optional) PolicyCheckAgent — detects important warnings, constraints, or inconsistencies in policies.

A router decides:

question about a specific process → QA,

request “explain this in simpler terms” → Explainer,

request “give me a brief of this document” → Summarizer.

4.2. LangGraph Workflow

Use LangGraph for orchestration.

Example graph:

Node Router — analyzes the user request and picks a branch:

QA_FLOW — content-based question,

SUMMARY_FLOW — document summary request,

EXPLAIN_FLOW — explanation/simplification request.

QA_FLOW:

Retrieve context,

Generate answer,

(Optional step) send answer to ExplainerAgent.

SUMMARY_FLOW:

Get full document text,

Chunk the document,

Generate local summaries,

Generate a final global summary.

EXPLAIN_FLOW:

Explain given text or answer.

You can additionally use:

dialogue memory (context between user turns),

checkpoints (saving processing state for long-running requests).

5. Non-functional Requirements
5.1. Tech Stack

Backend: FastAPI

Language: Python

LLM/AI: OpenAI API via LangChain

RAG: LangChain + Chroma/FAISS (or similar vector store)

Orchestration: initially LangChain chains, later LangGraph

Storage:

document files on disk,

metadata in JSON/SQLite,

vector store in data/index/.

Configuration:

.env for secrets and settings (OPENAI_API_KEY, ENV, etc.).

Deployment:

Docker,

Railway (or a similar PaaS).

6. Project Architecture Structure

Suggested structure:

business-assistant/
  app/
    __init__.py
    main.py             # FastAPI entry point
    config.py           # config, .env loading
    deps.py             # shared dependencies (vectorstore, LLM, etc.)

    routers/
      __init__.py
      docs.py           # document upload and listing
      qa.py             # /ask endpoint
      summary.py        # document summaries (optional separate router)

    core/
      llm.py            # LLM client initialization
      rag.py            # retrieve + generation pipeline
      agents.py         # Explainer, Summarizer, etc.
      graph.py          # LangGraph workflow (in the advanced stage)

    storage/
      __init__.py
      models.py         # Pydantic schemas: DocMeta, Question, Answer
      repo.py           # metadata persistence layer
      vectorstore.py    # vector store initialization and operations

  data/
    docs/               # uploaded documents
    index/              # vector index files

  docker/
    Dockerfile
    nginx.conf          # optional, for reverse proxy

  .env.example
  requirements.txt
  README.md

7. Logical Development Stages (without time references)

Basic API and Document Upload

FastAPI app with /health,

/docs/upload + file saving,

simple metadata storage.

RAG Core

Document text parsing,

Creating and updating the vector store,

/ask endpoint returning answer + sources.

Extended Modes

qa+explain mode,

dedicated summary endpoint,

Explainer and Summarizer functions/agents.

Multi-Agent and LangGraph

Router logic by request type,

branched processing flows,

optional memory/checkpoints.

Production Wrap

Dockerfile,

.env and configuration,

Railway deployment,

improved README with request examples and an architecture diagram.
