# AI Notes

## What I Built

I designed and implemented this Codebase Q&A app. I chose the tech stack (FastAPI, React, Qdrant, LangChain), defined the architecture (Route → Controller → Service → Helper), and wrote the core logic and flows. I built the retrieval pipeline (similarity search, context building, prompt design), the codebase loader with line-range metadata, the GitHub clone flow, and the health check endpoint. I set up Docker, environment variables, and project structure. I wrote the API integration and error handling on the frontend. I manually tested all features and fixed issues I found.

## Where I Used AI

AI was used as a coding assistant. I prompted it for:

- **Boilerplate and scaffolding**: Help with folder layout, initial file structure
- **Component structure**: UI skeleton for React components (I then styled and wired them up)
- **Bug fixes**: When stuck on errors like `ModuleNotFoundError`, wrong import paths, `onClick` vs `onChange` on file inputs, variable shadowing
- **Implementations I asked for**: Zip extractor, chunking logic, Qdrant integration - I specified the requirements and reviewed the output
- **Small fixes**: `logger.info` formatting, `__init__.py` placement, etc.

## What I Did Without AI

- **Architecture**: Controller/service/helper layering, where status codes belong
- **File naming and folder structure**: Named folders, project layout
- **Retrieval pipeline**: Similarity search, context building, prompt design
- **Docker setup**: Created `docker-compose.yml` for Qdrant
- **Environment variables**: `.env` with API keys, verified `dotenv` loading
- **Testing**: Manually tested zip upload, GitHub connect, Q&A pipeline, search, refactor, health checks
- **Debugging**: Wrong filename (`docker.compose.yml` vs `docker-compose.yml`), missing `__init__.py`, `await` on non-async constructor
- **Code review**: All AI-suggested code was reviewed, edited, and integrated by me

## LLM and Provider

| Component   | Provider | Model                      | Why                                                                                  |
| ----------- | -------- | -------------------------- | ------------------------------------------------------------------------------------ |
| Embeddings  | OpenAI   | `text-embedding-3-small`   | Good quality, 1536 dimensions, cost-effective for semantic search on code chunks     |
| Chat/Answer | OpenAI   | `gpt-4o-mini`              | Cost-effective, fast, accurate for grounded Q&A with provided context                 |

**Why OpenAI?** Reliable API, strong documentation, good performance for RAG use cases. `gpt-4o-mini` balances quality and cost for codebase Q&A. `text-embedding-3-small` is sufficient for code chunk similarity without the higher cost of `text-embedding-3-large`.

**Why Qdrant?** Open-source vector database, runs via Docker, clean Python SDK, integrates well with LangChain. Good for local development with no cloud dependency.
