from fastapi import HTTPException
from app.services.chat.chatService import process_question, get_history, get_refactor_suggestions_service, search_codebase_service


class ChatController:
    async def ask(self, query: str):
        try:
            result = await process_question(query)
            return {
                "success": True,
                "statusCode": 200,
                "message": "Answer generated successfully",
                "data": result
            }
        except ValueError as e:
            raise HTTPException(status_code=400, detail={
                "success": False,
                "statusCode": 400,
                "message": str(e)
            })
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail={
                "success": False,
                "statusCode": 404,
                "message": str(e)
            })
        except Exception as e:
            raise HTTPException(status_code=500, detail={
                "success": False,
                "statusCode": 500,
                "message": f"Failed to generate answer: {str(e)}"
            })

    def history(self):
        return {
            "success": True,
            "statusCode": 200,
            "message": "Last 10 Q&As",
            "data": get_history(),
        }

    def refactor_suggestions(self, query: str):
        try:
            result = get_refactor_suggestions_service(query)
            return {
                "success": True,
                "statusCode": 200,
                "message": "Refactor suggestions generated",
                "data": result,
            }
        except ValueError as e:
            raise HTTPException(status_code=400, detail={"success": False, "statusCode": 400, "message": str(e)})
        except Exception as e:
            raise HTTPException(status_code=500, detail={"success": False, "statusCode": 500, "message": str(e)})

    def search(self, query: str, k: int = 10):
        result = search_codebase_service(query, k=k)
        return {
            "success": True,
            "statusCode": 200,
            "message": "Search results",
            "data": {"results": result},
        }


chatController = ChatController()
