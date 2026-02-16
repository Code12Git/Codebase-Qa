# Codebase Q&A

A full-stack web app that lets you upload a zip of a codebase or connect a public GitHub repo, ask questions about your code, and get AI-generated answers with file paths, line ranges, and code snippets.

## Features

- **Upload codebase** - Drag and drop a `.zip` file or connect a public GitHub repo URL
- **Ask questions** - Ask things like "Where is auth handled?" or "How do retries work?"
- **Answers with proof** - Get file paths, line ranges, and code snippets; open referenced files in the UI
- **Search** - Search-only mode (no LLM) for matching chunks
- **Refactor suggestions** - Describe an area to get refactor ideas with proof
- **Last 10 Q&As** - History page shows recent questions and answers
- **Home page** - Simple home page with clear steps on how to use the app
- **Status page** - Health of backend, database (Qdrant), and LLM connection
- **Input validation** - Empty questions, invalid zip, invalid GitHub URL are handled with clear errors

## Tech Stack

| Layer       | Technology                          |
| ----------- | ----------------------------------- |
| Frontend    | React 19, Vite, TypeScript, Tailwind CSS v4 |
| Backend     | FastAPI (Python 3.13), Uvicorn      |
| Vector DB   | Qdrant (via Docker)                 |
| Embeddings  | OpenAI `text-embedding-3-small`     |
| LLM         | OpenAI `gpt-4o-mini`               |
| Orchestration | LangChain                         |

## How to Run

### Prerequisites

- Node.js 18+
- Python 3.13+
- Docker (for Qdrant)
- OpenAI API key
- Git (for GitHub repo cloning)

### 1. Start Qdrant

```bash
cd backend
docker compose up -d
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in `backend/`:

```
OPENAI_API_KEY=your-openai-api-key
QDRANT_URL=http://localhost:6333
```

Start the server:

```bash
fastapi dev app/main.py
```

Backend runs at `http://localhost:8000`.

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Project Structure

```
aggroso/
├── backend/
│   ├── app/
│   │   ├── api/              # Route definitions (documents, chat, health)
│   │   ├── controllers/      # Response shaping, HTTP status codes
│   │   ├── services/         # Business logic
│   │   └── helpers/          # File I/O, codebase loader, vector search, LLM
│   ├── data/codebases/       # Extracted codebases (zip or cloned repos)
│   ├── docker-compose.yml    # Qdrant container
│   ├── .env                  # API keys and config
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/              # Axios API calls
│   │   ├── components/       # Reusable UI components
│   │   ├── pages/            # Home, Workspace, History, Status pages
│   │   └── helpers/          # Axios instances
│   └── package.json
├── README.md
├── AI_NOTES.md
├── ABOUTME.md
└── PROMPTS_USED.md
```

## What is Done

- Zip upload (drag and drop)
- GitHub repo connection (public repos only)
- Codebase indexing with line-range metadata
- Question answering with file paths, line ranges, and snippets
- Open referenced files in modal
- Search codebase (no LLM)
- Refactor suggestions with proof
- Last 10 Q&As saved (in-memory)
- Home page with clear steps
- Status page (backend, database, LLM health)
- Input validation (empty questions, invalid zip, invalid GitHub URL)
- Loading states and error UI

## What is Not Done

- Document deletion
- PDF file support
- User authentication
- Persistent Q&A history (currently in-memory, lost on restart)
- File size limits on frontend
- Deployment configuration
- Unit and integration tests
