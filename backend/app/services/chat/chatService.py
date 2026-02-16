from app.helpers.chatProcess import ask_question, get_qa_history, get_refactor_suggestions, search_codebase


async def  process_question(query: str) -> dict:
    result = ask_question(query)
    return result


def get_history():
    return get_qa_history()


def get_refactor_suggestions_service(query: str) -> dict:
    return get_refactor_suggestions(query)


def search_codebase_service(query: str, k: int = 10) -> list:
    return search_codebase(query, k=k)