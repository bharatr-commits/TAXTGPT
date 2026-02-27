"""
TaxGPT API - Financial chatbot with hybrid vector + graph search
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import sys
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.core.search.hybrid_search import HybridSearch

app = FastAPI(
    title="TaxGPT API",
    description="Financial chatbot with hybrid vector + graph search (Assignment Demo)",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize search engine
search_engine = None

@app.on_event("startup")
async def startup_event():
    """Initialize search engine on startup"""
    global search_engine
    logger.info("=" * 80)
    logger.info("Starting TaxGPT API...")
    logger.info("=" * 80)
    try:
        search_engine = HybridSearch()
        logger.info("TaxGPT API ready")
    except Exception as e:
        logger.error(f"Failed to initialize search engine: {e}")
        raise

class QueryRequest(BaseModel):
    question: str
    k: Optional[int] = 5

class AnswerResponse(BaseModel):
    question: str
    answer: str
    sources: list
    source_breakdown: dict
    confidence: str

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "TaxGPT API",
        "version": "1.0.0",
        "status": "running",
        "description": "Hybrid vector + graph search for tax questions",
        "assignment": "TaxGPT Backend Engineer Assignment",
        "features": [
            "Vector-based semantic search (FAISS)",
            "Graph-based relationship search (NetworkX)",
            "SQL queries for structured data (SQLite)",
            "Hybrid ranking combining all sources"
        ]
    }

@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "search_engine": "initialized" if search_engine else "not ready",
        "components": {
            "vector_search": "ready" if search_engine else "not ready",
            "graph_search": "ready" if search_engine else "not ready",
            "sql_database": "ready" if search_engine else "not ready"
        }
    }

@app.post("/search")
async def search(request: QueryRequest):
    """
    Search endpoint using hybrid vector + graph approach
    
    This endpoint demonstrates the core assignment requirement:
    "Combine vector-based AND graph-based approaches for retrieval"
    
    Returns search results from:
    - Vector search (semantic similarity)
    - Graph search (relationship traversal)
    - SQL queries (structured data)
    """
    if not search_engine:
        raise HTTPException(status_code=503, detail="Search engine not ready")
    
    try:
        results = search_engine.search(request.question, k=request.k)
        return results
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/answer", response_model=AnswerResponse)
async def answer(request: QueryRequest):
    """
    Answer endpoint - generates answer from hybrid search results
    
    Demonstrates:
    1. Vector search for semantic content
    2. Graph search for related concepts
    3. SQL queries for structured data
    4. Combined ranking (60% vector, 30% graph, 10% SQL)
    """
    if not search_engine:
        raise HTTPException(status_code=503, detail="Search engine not ready")
    
    try:
        # Get hybrid search results
        search_results = search_engine.search(request.question, k=5)
        
        # Generate answer from results
        combined_results = search_results['combined_results']
        
        if not combined_results:
            return AnswerResponse(
                question=request.question,
                answer="I couldn't find relevant information to answer your question. Please try rephrasing or ask about tax forms, deductions, or filing requirements.",
                sources=[],
                source_breakdown=search_results['source_breakdown'],
                confidence="low"
            )
        
        # Build answer from top results
        top_result = combined_results[0]
        answer_text = top_result['content'][:500]
        
        # Add context from other sources if available
        if len(combined_results) > 1:
            answer_text += "\n\nAdditional context:\n"
            for result in combined_results[1:3]:
                source_type = result['source_type'].upper()
                answer_text += f"[{source_type}] {result['content'][:200]}...\n\n"
        
        # Determine confidence based on score and source diversity
        top_score = top_result.get('final_score', 0)
        source_count = len(set(r['source_type'] for r in combined_results))
        
        if top_score > 0.7 and source_count >= 2:
            confidence = "high"
        elif top_score > 0.4 or source_count >= 2:
            confidence = "medium"
        else:
            confidence = "low"
        
        return AnswerResponse(
            question=request.question,
            answer=answer_text,
            sources=[{
                'content': r['content'][:200] + '...' if len(r['content']) > 200 else r['content'],
                'source_type': r['source_type'],
                'score': round(r['final_score'], 3)
            } for r in combined_results[:5]],
            source_breakdown=search_results['source_breakdown'],
            confidence=confidence
        )
        
    except Exception as e:
        logger.error(f"Answer generation error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*80)
    print("Starting TaxGPT API Server...")
    print("="*80)
    print("\nAccess API at: http://localhost:8000")
    print("API Docs at: http://localhost:8000/docs")
    print("\nPress CTRL+C to stop\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
