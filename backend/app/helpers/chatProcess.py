from langchain_qdrant import QdrantVectorStore
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
from openai import OpenAI
import os
import logging
from collections import deque

load_dotenv()

logger = logging.getLogger(__name__)

openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
CODEBASE_COLLECTION = "codebase_collection"
SAMPLE_COLLECTION = "sample_collection"
MAX_HISTORY = 10

_qa_history: deque = deque(maxlen=MAX_HISTORY)


def _qdrant_kwargs():
    kwargs = {"url": QDRANT_URL}
    if QDRANT_API_KEY:
        kwargs["api_key"] = QDRANT_API_KEY
    return kwargs


def get_vector_store(collection_name: str):
    embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")
    return QdrantVectorStore.from_existing_collection(
        collection_name=collection_name,
        embedding=embedding_model,
        **_qdrant_kwargs(),
    )


def _source_to_proof(s: dict) -> dict:
    """Build proof entry: file_path, line range, snippet, link info."""
    return {
        "file_path": s.get("source", "Unknown"),
        "start_line": s.get("start_line"),
        "end_line": s.get("end_line"),
        "snippet": s.get("content", ""),
        "codebase_id": s.get("codebase_id"),
        "score": s.get("score"),
    }


def retrieve_chunks(query: str, k: int = 8, use_codebase: bool = True):
    """Search Qdrant; prefer codebase_collection, fallback to sample_collection."""
    try:
        coll = CODEBASE_COLLECTION if use_codebase else SAMPLE_COLLECTION
        vector_db = get_vector_store(coll)
        results = vector_db.similarity_search_with_score(query, k=k)
    except Exception as e:
        logger.warning("Codebase collection not available: %s", e)
        if use_codebase:
            try:
                vector_db = get_vector_store(SAMPLE_COLLECTION)
                results = vector_db.similarity_search_with_score(query, k=k)
            except Exception:
                return []
        else:
            return []

    sources = []
    for doc, score in results:
        meta = doc.metadata or {}
        sources.append({
            "content": doc.page_content,
            "source": meta.get("source", "Unknown"),
            "start_line": meta.get("start_line"),
            "end_line": meta.get("end_line"),
            "codebase_id": meta.get("codebase_id"),
            "score": round(float(score), 4) if score is not None else None,
        })
    return sources


def generate_answer(query: str, sources: list[dict], for_refactor: bool = False) -> str:
    """Send query + retrieved context to OpenAI; optionally ask for refactor suggestions."""
    context = "\n\n---\n\n".join(
        [
            f"File: {s['source']}"
            + (f" (lines {s.get('start_line')}-{s.get('end_line')})" if s.get("start_line") else "")
            + f"\nContent:\n{s['content']}"
            for s in sources
        ]
    )

    if for_refactor:
        system_prompt = f"""You are a senior developer. Based on the code snippets below, suggest concrete refactors (e.g. extract function, rename, simplify condition).
For each suggestion: what to change, why, and optionally a short code sketch. Be concise.

Context:
{context}
"""
    else:
        system_prompt = f"""You are a helpful assistant that answers questions about the codebase using ONLY the provided context.

Rules:
- Answer based strictly on the context. Cite file paths and line ranges when relevant (e.g. "In src/auth.py lines 10-20").
- If the context doesn't contain enough information, say so.
- Be concise and accurate.

Context:
{context}
"""

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ],
        temperature=0.3,
    )
    return response.choices[0].message.content


def ask_question(query: str) -> dict:
    """Full pipeline: retrieve from codebase , answer with proof, update history."""
    if not query or not query.strip():
        raise ValueError("Question cannot be empty")

    logger.info("Processing question: %s", query)
    sources = retrieve_chunks(query, k=8, use_codebase=True)

    if not sources:
        return {
            "answer": "No relevant code or documents found. Upload a codebase (zip or GitHub) or documents first.",
            "sources": [],
            "snippets": [],
        }

    answer = generate_answer(query, sources, for_refactor=False)
    proof_sources = [_source_to_proof(s) for s in sources]
    snippets = [s["snippet"] for s in proof_sources]

    entry = {
        "question": query,
        "answer": answer,
        "sources": proof_sources,
        "snippets": snippets,
    }
    _qa_history.append(entry)

    return {
        "answer": answer,
        "sources": proof_sources,
        "snippets": snippets,
    }


def get_qa_history() -> list[dict]:
    """Return last 10 Q&As (newest last)."""
    return list(_qa_history)


def get_refactor_suggestions(query: str) -> dict:
    """Retrieve relevant code and ask LLM for refactor suggestions."""
    if not query or not query.strip():
        raise ValueError("Question or topic is required")
    sources = retrieve_chunks(query, k=6, use_codebase=True)
    if not sources:
        return {
            "suggestions": "No relevant code found. Upload a codebase first.",
            "sources": [],
        }
    text = generate_answer(query, sources, for_refactor=True)
    return {
        "suggestions": text,
        "sources": [_source_to_proof(s) for s in sources],
    }


def search_codebase(query: str, k: int = 10) -> list[dict]:
    """Search only: return matching chunks with file path and line ranges."""
    sources = retrieve_chunks(query, k=k, use_codebase=True)
    return [_source_to_proof(s) for s in sources]