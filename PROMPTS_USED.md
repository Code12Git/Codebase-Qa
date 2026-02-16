# Prompts Used

A record of prompts used during development of this application. No agent responses, API keys, or sensitive data included.

---

## 1. Initial Setup

> Build a web app where I can: upload a zip of a small codebase (or connect a public GitHub repo URL), ask questions, get an answer with file paths + line ranges, links to referenced files, show retrieved code snippets separately, save last 10 Q&As. Add search, tags, or generate refactor suggestions.Make UI only, no logic. Backend and frontend should be in separate folders.

> Use Tailwind CSS

> Just drag functionality should remain, remove all other logic

## 2. Frontend - Document Upload

> Add drag and drop also

> Make handleDrop actually call uploadDocument

## 3. Backend - File Upload

> Fix ModuleNotFoundError (import paths)

> Fix TypeError unhashable dict key

> Add structured response format in documentController (success, statusCode, message, data)

## 4. Frontend - API Error Handling

> Update frontend to extract backend error messages using axios.isAxiosError

## 5. Document Listing

> We have to get all documents we uploaded

> Handle the response format: {success, statusCode, message, data}

> Fix: 18718 - Invalid Date document format issue


## 6. Backend - Zip Text Extraction and Indexing

> What do we use for zip extractor

> Zip Exractor Functionality is very complicated can u implement it so i can know how can i implement it.

## 7. Backend - Chunk Making from zip folder
> I have uploaded zip but how can we make each file into chunk and store its info in qdrant db.

## 8. Retrieval Phase - Q&A

> I have made the retrieval phase you just make the retrieval phase perfect with statusCode.

> Fix: logger.info not printing document and score (use f-strings)

## 9. Architecture Decisions

> Where should we make docker compose file

> For statusCode I should use controller only for production grade application right because i am from javascript background mainly so i should use same as we make in javascript.

> Why __init__.py is used and where we have to use them

> Does one __init__.py in controllers cover subfolders (answer: no, each folder needs its own)



