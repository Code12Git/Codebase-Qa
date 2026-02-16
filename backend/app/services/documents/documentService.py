from pathlib import Path
from fastapi import UploadFile
from app.helpers.fileLoader import file_loader
from app.helpers.textExtractor import text_extractor
from app.helpers.codebaseLoader import load_and_chunk_codebase
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from fastapi import BackgroundTasks
from dotenv import load_dotenv
import os
import traceback


load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
CODEBASE_COLLECTION = "codebase_collection"


def _qdrant_kwargs():
    kwargs = {"url": QDRANT_URL}
    if QDRANT_API_KEY:
        kwargs["api_key"] = QDRANT_API_KEY
    return kwargs


def _get_codebase_vector_store():
    return QdrantVectorStore.from_existing_collection(
        collection_name=CODEBASE_COLLECTION,
        embedding=OpenAIEmbeddings(model="text-embedding-3-small"),
        **_qdrant_kwargs(),
    )


async def process_and_store_codebase(codebase_id: str):
    """Load codebase from disk, chunk with line ranges, embed and store in Qdrant."""
    try:
        root = file_loader.get_codebase_path(codebase_id)
        chunks = load_and_chunk_codebase(
            Path(root),
            codebase_id=codebase_id,
            chunk_size_lines=40,
            overlap_lines=8,
        )
        if not chunks:
            print("No chunks from codebase. Skipping insert.")
            return
        embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")
        try:
            client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
            collections = [c.name for c in client.get_collections().collections]
            if CODEBASE_COLLECTION in collections:
                vector_store = _get_codebase_vector_store()
                vector_store.add_documents(chunks)
                print("Added codebase chunks to existing collection.")
            else:
                QdrantVectorStore.from_documents(
                    documents=chunks,
                    embedding=embedding_model,
                    collection_name=CODEBASE_COLLECTION,
                    **_qdrant_kwargs(),
                )
                print("Created codebase collection and stored chunks.")
        except Exception as e:
            print("Qdrant check failed, creating with from_documents:", e)
            QdrantVectorStore.from_documents(
                documents=chunks,
                embedding=embedding_model,
                collection_name=CODEBASE_COLLECTION,
                **_qdrant_kwargs(),
            )
        print("Codebase stored in Qdrant successfully:", codebase_id)
    except Exception:
        print("Codebase indexing error:")
        traceback.print_exc()


async def process_and_store(filename: str):
    try:
        print("Processing file:", filename)

        docs = text_extractor.extract(filename)
        print("Total docs:", len(docs))

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )

        chunks = text_splitter.split_documents(docs)
        print("Total chunks:", len(chunks))

        if not chunks:
            print("No chunks created. Skipping Qdrant insert.")
            return

        embedding_model = OpenAIEmbeddings(model="text-embedding-3-small")

        print("Inserting into Qdrant...")

        QdrantVectorStore.from_documents(
            documents=chunks,
            embedding=embedding_model,
            collection_name="sample_collection",
            **_qdrant_kwargs(),
        )

        print("Stored in Qdrant successfully")

    except Exception:
        print("Qdrant background error:")
        traceback.print_exc()

async def upload_document(file: UploadFile, background_tasks: BackgroundTasks):
    name = (file.filename or "").lower()
    if name.endswith(".zip"):
        codebase_id = await file_loader.save_zip(file)
        background_tasks.add_task(process_and_store_codebase, codebase_id)
        return {"message": "Zip uploaded. Indexing codebase in background.", "codebase_id": codebase_id}
    filename = await file_loader.save(file)
    background_tasks.add_task(process_and_store, filename)
    return {"message": "File uploaded. Processing in background."}

async def get_all_documents():
    files = file_loader.get_all_files()
    return files

async def get_document_content(filename: str):
    content = file_loader.get_file_content(filename)
    return {"filename": filename, "content": content}



async def upload_zip(file: UploadFile, background_tasks: BackgroundTasks):
    codebase_id = await file_loader.save_zip(file)
    background_tasks.add_task(process_and_store_codebase, codebase_id)
    return {"message": "Zip uploaded. Indexing codebase in background.", "codebase_id": codebase_id}


def connect_github(repo_url: str):
    codebase_id = file_loader.clone_github_repo(repo_url)
    return {"message": "Repository cloned. Call index endpoint to index.", "codebase_id": codebase_id}


async def index_codebase(codebase_id: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(process_and_store_codebase, codebase_id)
    return {"message": "Indexing started in background.", "codebase_id": codebase_id}


def list_codebases():
    return file_loader.list_codebases()


def get_codebase_file_content(codebase_id: str, relative_path: str):
    content = file_loader.get_file_in_codebase(codebase_id, relative_path)
    return {"codebase_id": codebase_id, "path": relative_path, "content": content}


upload_docs = upload_document