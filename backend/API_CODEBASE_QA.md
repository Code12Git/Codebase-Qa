# Codebase Q&A with Proof – API Summary

## Ingest codebase

- **POST /documents/codebases/upload-zip**  
  Body: multipart file (`.zip` of a small codebase).  
  Response: `{ "data": { "codebase_id": "...", "message": "..." } }`.  
  Indexing runs in the background.

- **POST /documents/codebases/connect-github**  
  Body: `{ "repo_url": "https://github.com/owner/repo" }`.  
  Clones the repo and starts indexing.  
  Response: `{ "data": { "codebase_id": "...", "message": "..." } }`.

- **POST /documents/codebases/{codebase_id}/index**  
  Trigger (re)indexing for a codebase (optional; zip and GitHub already trigger it).

- **GET /documents/codebases**  
  List all codebases: `{ "data": [ { "codebase_id", "path" }, ... ] }`.

## Ask questions (with proof)

- **POST /chat/ask**  
  Body: `{ "question": "Where is auth handled?" }`.  
  Response:
  ```json
  {
    "data": {
      "answer": "...",
      "sources": [
        {
          "file_path": "src/auth/login.py",
          "start_line": 10,
          "end_line": 25,
          "snippet": "...",
          "codebase_id": "uuid"
        }
      ],
      "snippets": [ "...", "..." ]
    }
  }
  ```
  Use `codebase_id` + `file_path` to link to the file (see below).

## Link to referenced files

- **GET /documents/codebases/{codebase_id}/file?path={relative_path}**  
  Returns file content for a path inside the codebase.  
  Example: `?path=src/auth/login.py`.  
  Use this to build “open file” links in the UI.

## Last 10 Q&As

- **GET /chat/history**  
  Returns the last 10 Q&As:  
  `{ "data": [ { "question", "answer", "sources", "snippets" }, ... ] }`.

## Extras

- **GET /chat/search?q=retries&k=10**  
  Search-only (no LLM): matching chunks with `file_path`, `start_line`, `end_line`, `snippet`, `codebase_id`.

- **POST /chat/refactor-suggestions**  
  Body: `{ "question": "error handling in api layer" }`.  
  Returns refactor suggestions plus the same proof shape (`sources` with file path and line ranges).

## Env

- `QDRANT_URL` – Qdrant instance URL.
- `OPENAI_API_KEY` – for embeddings and chat.

## Flow

1. Ingest: upload zip or connect GitHub → get `codebase_id`.
2. Wait a few seconds for background indexing (or poll /documents/codebases).
3. POST /chat/ask with a question → get answer + `sources` (file path, line range, snippet, `codebase_id`).
4. In the UI: show answer, list sources as links; each link → GET `/documents/codebases/{codebase_id}/file?path={file_path}` to show the file.
5. GET /chat/history to show last 10 Q&As.
