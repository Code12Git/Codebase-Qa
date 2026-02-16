from fastapi import HTTPException
from app.services.documents.documentService import (
    upload_docs,
    get_all_documents,
    get_document_content,
    upload_zip as svc_upload_zip,
    connect_github as svc_connect_github,
    index_codebase as svc_index_codebase,
    list_codebases as svc_list_codebases,
    get_codebase_file_content as svc_get_codebase_file,
)
from fastapi import BackgroundTasks

    
class DocumentController:
    async def upload(self, file, background_tasks: BackgroundTasks):
        try:
            result = await upload_docs(file,background_tasks)
            return {
                "success": True,
                "statusCode": 200,
                "message": "Document uploaded successfully",
                "data": result
            }
        except ValueError as e:
            raise HTTPException(status_code=400, detail={
                "success": False,
                "statusCode": 400,
                "message": str(e)
            })
        except OSError as e:
            raise HTTPException(status_code=500, detail={
                "success": False,
                "statusCode": 500,
                "message": f"File system error: {str(e)}"
            })
        except Exception as e:
            raise HTTPException(status_code=500, detail={
                "success": False,
                "statusCode": 500,
                "message": f"Unexpected error: {str(e)}"
            })

    async def get_all(self):
        try:
            documents = await get_all_documents()
            return {
                "success": True,
                "statusCode": 200,
                "message": "Documents retrieved successfully",
                "data": documents
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail={
                "success": False,
                "statusCode": 500,
                "message": f"Failed to retrieve documents: {str(e)}"
            })

    async def get_content(self, filename: str):
        try:
            result = await get_document_content(filename)
            return {
                "success": True,
                "statusCode": 200,
                "message": "Document content retrieved successfully",
                "data": result
            }
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail={
                "success": False,
                "statusCode": 404,
                "message": str(e)
            })
        except ValueError as e:
            raise HTTPException(status_code=400, detail={
                "success": False,
                "statusCode": 400,
                "message": str(e)
            })
        except OSError as e:
            raise HTTPException(status_code=500, detail={
                "success": False,
                "statusCode": 500,
                "message": f"File system error: {str(e)}"
            })
        except Exception as e:
            raise HTTPException(status_code=500, detail={
                "success": False,
                "statusCode": 500,
                "message": f"Unexpected error: {str(e)}"
            })

    async def upload_zip(self, file, background_tasks: BackgroundTasks):
        try:
            result = await svc_upload_zip(file, background_tasks)
            return {"success": True, "statusCode": 200, "message": "Zip uploaded. Indexing in background.", "data": result}
        except ValueError as e:
            raise HTTPException(status_code=400, detail={"success": False, "statusCode": 400, "message": str(e)})
        except Exception as e:
            raise HTTPException(status_code=500, detail={"success": False, "statusCode": 500, "message": str(e)})

    def connect_github(self, repo_url: str):
        try:
            result = svc_connect_github(repo_url)
            return {"success": True, "statusCode": 200, "message": "Repository cloned.", "data": result}
        except ValueError as e:
            raise HTTPException(status_code=400, detail={"success": False, "statusCode": 400, "message": str(e)})
        except Exception as e:
            raise HTTPException(status_code=500, detail={"success": False, "statusCode": 500, "message": str(e)})

    async def index_codebase(self, codebase_id: str, background_tasks: BackgroundTasks):
        try:
            result = await svc_index_codebase(codebase_id, background_tasks)
            return {"success": True, "statusCode": 200, "message": "Indexing started.", "data": result}
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail={"success": False, "statusCode": 404, "message": str(e)})
        except Exception as e:
            raise HTTPException(status_code=500, detail={"success": False, "statusCode": 500, "message": str(e)})

    def list_codebases(self):
        try:
            data = svc_list_codebases()
            return {"success": True, "statusCode": 200, "message": "Codebases retrieved.", "data": data}
        except Exception as e:
            raise HTTPException(status_code=500, detail={"success": False, "statusCode": 500, "message": str(e)})

    def get_codebase_file(self, codebase_id: str, relative_path: str):
        try:
            data = svc_get_codebase_file(codebase_id, relative_path)
            return {"success": True, "statusCode": 200, "message": "File content retrieved.", "data": data}
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail={"success": False, "statusCode": 404, "message": str(e)})
        except ValueError as e:
            raise HTTPException(status_code=400, detail={"success": False, "statusCode": 400, "message": str(e)})
        except Exception as e:
            raise HTTPException(status_code=500, detail={"success": False, "statusCode": 500, "message": str(e)})


documentController = DocumentController()