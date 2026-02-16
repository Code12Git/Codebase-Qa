"""
Load codebase from a directory: discover code files, chunk with line ranges,
and produce LangChain documents with metadata (source, start_line, end_line).
"""
from pathlib import Path
from langchain_core.documents import Document
import logging

logger = logging.getLogger(__name__)

CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".tsx", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".scala", ".rb", ".php",
    ".c", ".h", ".cpp", ".hpp", ".cc", ".cxx",
    ".cs", ".vb", ".fs", ".swift", ".m", ".mm",
    ".sql", ".sh", ".bash", ".zsh", ".yaml", ".yml",
    ".json", ".md", ".txt", ".rst", ".html", ".css", ".scss",
    ".vue", ".svelte", ".elm",
}

SKIP_DIRS = {
    "node_modules", "__pycache__", ".git", "venv", ".venv", "env",
    "dist", "build", ".next", ".nuxt", "target", "vendor",
    ".idea", ".vscode", "coverage", ".pytest_cache", ".mypy_cache",
}


def _is_code_file(path: Path) -> bool:
    return path.suffix.lower() in CODE_EXTENSIONS and path.is_file()


def load_codebase_documents(root_path: Path, codebase_id: str) -> list[Document]:
    """
    Walk root_path, load all code files, and return one Document per file
    with metadata: source (relative path), codebase_id, full_path.
    """
    root = Path(root_path).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Codebase path is not a directory: {root}")

    docs = []
    for item in root.rglob("*"):
        if item.is_file() and _is_code_file(item):
            try:
                rel = item.relative_to(root)
                if any(part in SKIP_DIRS for part in rel.parts):
                    continue
                content = item.read_text(encoding="utf-8", errors="replace")
                docs.append(
                    Document(
                        page_content=content,
                        metadata={
                            "source": str(rel),
                            "codebase_id": codebase_id,
                            "full_path": str(item),
                        },
                    )
                )
            except Exception as e:
                logger.warning("Skip file %s: %s", item, e)
    return docs


def chunk_document_with_line_ranges(
    doc: Document,
    chunk_size_lines: int = 40,
    overlap_lines: int = 8,
) -> list[Document]:
    """
    Split a single file document into chunks that preserve line ranges.
    Each chunk gets metadata: source, start_line, end_line, codebase_id.
    """
    lines = doc.page_content.splitlines()
    if not lines:
        return []

    meta = doc.metadata.copy()
    chunks = []
    start = 0
    while start < len(lines):
        end = min(start + chunk_size_lines, len(lines))
        chunk_lines = lines[start:end]
        chunk_content = "\n".join(chunk_lines)
        chunk_meta = {
            **meta,
            "start_line": start + 1,
            "end_line": end,
        }
        chunks.append(
            Document(page_content=chunk_content, metadata=chunk_meta)
        )
        if end >= len(lines):
            break
        start = end - overlap_lines
    return chunks


def load_and_chunk_codebase(
    root_path: Path,
    codebase_id: str,
    chunk_size_lines: int = 40,
    overlap_lines: int = 8,
) -> list[Document]:
    """
    Load all code files from root_path and return chunked documents
    with line-range metadata for proof/citations.
    """
    file_docs = load_codebase_documents(root_path, codebase_id)
    all_chunks = []
    for doc in file_docs:
        all_chunks.extend(
            chunk_document_with_line_ranges(
                doc,
                chunk_size_lines=chunk_size_lines,
                overlap_lines=overlap_lines,
            )
        )
    logger.info("Codebase %s: %d files -> %d chunks", codebase_id, len(file_docs), len(all_chunks))
    return all_chunks
