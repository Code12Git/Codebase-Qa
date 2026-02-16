from fastapi import APIRouter
from pydantic import BaseModel
from app.controllers.chat.chatController import chatController


class QuestionRequest(BaseModel):
    question: str


chatRouter = APIRouter(prefix="/chat", tags=["chat"])


@chatRouter.post("/ask")
async def ask_question(body: QuestionRequest):
    return await chatController.ask(body.question)


@chatRouter.get("/history")
def get_history():
    """Return last 10 Q&As (question, answer, sources, snippets)."""
    return chatController.history()


@chatRouter.post("/refactor-suggestions")
def refactor_suggestions(body: QuestionRequest):
    """Get refactor suggestions for code related to the given question/topic."""
    return chatController.refactor_suggestions(body.question)


@chatRouter.get("/search")
def search(q: str = "", k: int = 10):
    """Search codebase: returns matching file paths, line ranges, and snippets (no LLM)."""
    return chatController.search(query=q or "", k=k)
