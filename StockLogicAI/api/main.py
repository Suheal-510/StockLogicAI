from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import os
import shutil
from typing import List

from . import models, database, document_processor, rag_engine

app = FastAPI(title="StockLogic AI API", description="API for Inventory Rule Intelligence Assistant")

DOCS_PATH = os.getenv("DOCS_PATH", "data/docs")
os.makedirs(DOCS_PATH, exist_ok=True)

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Uploads a PDF document, parses it, and adds it to the Vector DB."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    file_path = os.path.join(DOCS_PATH, file.filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        # Process and chunk
        chunks = document_processor.process_pdf(file_path)
        
        # Add to FAISS index
        success = rag_engine.add_documents_to_index(chunks)
        
        if success:
            return {"message": f"Successfully processed {file.filename} into {len(chunks)} chunks and updated index."}
        else:
            raise HTTPException(status_code=500, detail="Failed to update vector index.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query", response_model=models.QueryResponse)
async def query_knowledge_base(request: models.QueryRequest, db: Session = Depends(database.get_db)):
    """Queries the knowledge base and logs the analytics."""
    try:
        result = rag_engine.query_rag(request.query)
        
        answer = result["answer"]
        raw_sources = result["sources"]
        
        # Format sources
        formatted_sources = []
        source_texts = []
        for doc in raw_sources:
            metadata = doc.metadata
            snippet = models.SourceSnippet(
                source=metadata.get("source", "Unknown"),
                page=metadata.get("page", 0),
                content=doc.page_content
            )
            formatted_sources.append(snippet)
            source_texts.append(doc.page_content)
            
        # Optional: very basic confidence heuristics (could be improved)
        confidence = "High" if len(formatted_sources) > 0 else "Low"
        
        # Log to DB for analytics
        log_entry = database.QueryLog(
            user_query=request.query,
            generated_answer=answer,
            retrieved_context_snippets=str([s.content[:100] + "..." for s in formatted_sources]),
            confidence_score=confidence,
            session_id=request.session_id
        )
        db.add(log_entry)
        db.commit()
        
        return models.QueryResponse(
            answer=answer,
            sources=formatted_sources,
            confidence=confidence
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics")
async def get_analytics(db: Session = Depends(database.get_db)):
    """Returns basic query analytics for the admin dashboard."""
    logs = db.query(database.QueryLog).order_by(database.QueryLog.timestamp.desc()).limit(100).all()
    
    # Simple analytics: Total queries, recent queries
    total_queries = db.query(database.QueryLog).count()
    
    recent_queries = [
        {
            "query": log.user_query,
            "timestamp": log.timestamp,
            "confidence": log.confidence_score
        } for log in logs
    ]
    
    return {
        "total_queries": total_queries,
        "recent_queries": recent_queries
    }
