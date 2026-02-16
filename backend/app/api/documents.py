from fastapi import APIRouter, UploadFile, File, BackgroundTasks, Query
from pydantic import BaseModel
from app.controllers.documents.documentController import documentController

apiRouter = APIRouter(prefix="/documents", tags=["documents"])


@apiRouter.post("/upload")
async def upload_document(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    """Legacy single-file upload. For codebase zip use POST /documents/codebases/upload-zip."""
    if background_tasks is None:
        background_tasks = BackgroundTasks()
    return await documentController.upload(file, background_tasks)


@apiRouter.get("/")
async def get_all_documents():
    return await documentController.get_all()


@apiRouter.get("/codebases")
def list_codebases():
    return documentController.list_codebases()


@apiRouter.post("/codebases/upload-zip")
async def upload_zip(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    if background_tasks is None:
        background_tasks = BackgroundTasks()
    return await documentController.upload_zip(file, background_tasks)


class GitHubConnectRequest(BaseModel):
    repo_url: str


@apiRouter.post("/codebases/connect-github")
async def connect_github(body: GitHubConnectRequest, background_tasks: BackgroundTasks):
    result = documentController.connect_github(body.repo_url)
    codebase_id = result["data"]["codebase_id"]
    await documentController.index_codebase(codebase_id, background_tasks)
    return result


@apiRouter.post("/codebases/{codebase_id}/index")
async def index_codebase(codebase_id: str, background_tasks: BackgroundTasks):
    return await documentController.index_codebase(codebase_id, background_tasks)


@apiRouter.get("/codebases/{codebase_id}/file")
def get_codebase_file(codebase_id: str, path: str = Query(..., description="Relative path, e.g. src/main.py")):
    """Get file content for UI links to referenced files."""
    return documentController.get_codebase_file(codebase_id, path)


@apiRouter.get("/{filename}")
async def get_document_content(filename: str):
    return await documentController.get_content(filename)


upload = apiRouter