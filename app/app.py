from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import QueryRequest, QueryResponse, StatusResponse, Source
import os 

from app.rag_engine import RAGEngine
from app.config import get_settings

settings = get_settings()
os.environ["OPENAI_API_KEY"] = settings.openai_api_key 

app = FastAPI()

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_engine = RAGEngine()

@app.on_event("startup")
async def startup_event():
    """Initialize RAG engine on startup"""
    
    try:
        print("Starting DocQA RAG Assistant")
        rag_engine.initialize(force_rebuild=False)

    except Exception as e:
        print(f"Error initializing RAG engine: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error initializing RAG engine")


@app.post("/query", response_model=QueryResponse)
async def ask_question(request: QueryRequest) -> QueryResponse:
    """Query RAG engine"""
    try:
        if not request.question.strip():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Question cannot be empty") 
        
        result = rag_engine.query(request.question)
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
    

@app.post("/rebuild", response_model=StatusResponse)
async def rebuild_vectorstore():
    """
    Force rebuild the vector store from documents.
    
    Use this when you've added new documents to the documents folder.
    """
    try:
        print("\n Rebuild request received...")
        rag_engine.initialize(force_rebuild=True)
        
        return {
            "status": "success",
            "message": "Vector store rebuilt successfully"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Rebuild failed: {str(e)}"
        )