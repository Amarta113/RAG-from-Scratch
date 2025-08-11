from pydantic_models import QueryInput, QueryResponse, DocumentInfo
from typing import List
from fastapi import FastAPI, File, UploadFile, HTTPException
from db_utils import insert_application_logs, get_chat_history, get_all_documents, insert_document_record
from session import conversational_rag_query
from chroma_utils import collection, process_document, add_to_collection
import os 
import uuid
import logging
import shutil
import streamlit as st

logging.basicConfig(filename='app.log', level=logging.INFO)
app = FastAPI(title="RAG chatbot from scratch")


@app.post("/chat", response_model=QueryResponse)
def chat(query_input: QueryInput):

    model_name = query_input.model.value 
    session_id = query_input.session_id
    logging.info(f"Session ID: {session_id}, User Query: {query_input.question}")
   
    if not session_id:
        session_id = str(uuid.uuid4())

    try:
        answer, sources = conversational_rag_query(
                collection=collection,
                query=query_input.question,
                session_id=session_id,
                model=model_name
            )

    except Exception as e:
        logging.error(f"RAG error: {e}")
        print("🔴 LLM Failure:", e)
        raise HTTPException(status_code=500, detail="Failed to process the query.")

    logging.info(f"Session id: {session_id}, AI response: {answer}")
    return QueryResponse(answer=answer, session_id=session_id, model=query_input.model)

@app.get("/")
def read_root():
    return {"message": "API is running"}

@app.post("/upload-doc")
def upload_and_index_document(file: UploadFile = File(...)):
    allowed_extensions = ['.pdf', '.docx']
    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file type. Allowed types are: {', '.join(allowed_extensions)}")
    
    temp_file_path = f"temp_{file.filename}"
        
    try:
        # save upload file temprory
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        file_id = insert_document_record(file.filename)

        ids, chunks, metadatas = process_document(temp_file_path)
        success = add_to_collection(collection, ids, chunks, metadatas)

         # Success check
        if success is not False:  # `add_to_collection` doesn't return anything in your code
            return {
                "message": f"File {file.filename} has been successfully uploaded and indexed.",
                "file_id": file_id,
                "chunks_indexed": len(chunks)
            } 
        else:
             raise HTTPException(status_code=500, detail=f"Failed to index {file.filename}.")

    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
         