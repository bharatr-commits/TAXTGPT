# 🚀 Quick Implementation Plan - Complete the Assignment

**Current Time:** February 26, 2026 (Deadline Day)  
**Status:** 50% Complete  
**Critical Missing:** Graph Search + Chatbot API  
**Estimated Time Needed:** 15-20 hours (or 6-8 hours for MVP)

---

## 🎯 Two Paths Forward

### Path A: Full Implementation (15-20 hours) ⏰
Complete everything properly - need extension

### Path B: Quick MVP (6-8 hours) 🏃
Minimal viable product - can finish today

---

## 🏃 RECOMMENDED: Path B - Quick MVP (6-8 Hours)

Build the minimum to demonstrate hybrid search working.

### Step 1: Implement Graph Database (2 hours)

```python
# CREATE: backend/core/search/graph_db.py

from neo4j import GraphDatabase
import json

class TaxGraphDB:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            "bolt://localhost:7687",
            auth=("neo4j", "taxgptpassword")
        )
    
    def load_simplified_graph(self):
        """Load a simplified version of the knowledge graph"""
        # For MVP: Just load document sections and their relationships
        with self.driver.session() as session:
            # Create document nodes
            # Create section nodes
            # Create CONTAINS relationships
            pass
    
    def search_related_sections(self, concept: str, limit: int = 5):
        """Find related sections via graph traversal"""
        with self.driver.session() as session:
            query = """
            MATCH (s:Section)
            WHERE s.title CONTAINS $concept OR s.content CONTAINS $concept
            MATCH (s)-[:RELATES_TO*1..2]-(related:Section)
            RETURN DISTINCT related.title, related.id, related.content
            LIMIT $limit
            """
            result = session.run(query, concept=concept, limit=limit)
            return [dict(record) for record in result]
```

**Action Items:**
1. Start Neo4j: `docker-compose up -d`
2. Create `backend/core/search/graph_db.py`
3. Load simplified graph (just documents + sections)
4. Test basic graph queries

### Step 2: Implement Vector Search (1 hour)

```python
# CREATE: backend/core/search/vector_search.py

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from pathlib import Path

class TaxVectorSearch:
    def __init__(self):
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Load production vector store
        vector_store_path = Path(__file__).parent.parent.parent / "data" / "vectorstore" / "production"
        self.vector_store = FAISS.load_local(
            str(vector_store_path), 
            embeddings,
            allow_dangerous_deserialization=True
        )
    
    def search(self, query: str, k: int = 5):
        """Semantic search using vector embeddings"""
        results = self.vector_store.similarity_search_with_score(query, k=k)
        return [
            {
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": float(score)
            }
            for doc, score in results
        ]
```

**Action Items:**
1. Create `backend/core/search/vector_search.py`
2. Test vector search with sample queries
3. Verify FAISS index loads correctly

### Step 3: Implement Hybrid Search (1 hour)

```python
# CREATE: backend/core/search/hybrid_search.py

from .vector_search import TaxVectorSearch
from .graph_db import TaxGraphDB
from backend.database.query_tools import TaxDatabaseTools

class HybridSearchEngine:
    def __init__(self):
        self.vector = TaxVectorSearch()
        self.graph = TaxGraphDB()
        self.db = TaxDatabaseTools()
    
    def search(self, query: str):
        """Hybrid search combining vector + graph + SQL"""
        results = {
            "vector_results": [],
            "graph_results": [],
            "sql_results": []
        }
        
        # 1. Vector search (semantic)
        results["vector_results"] = self.vector.search(query, k=5)
        
        # 2. Graph search (relationships)
        # Extract key concepts from query
        concepts = self._extract_concepts(query)
        for concept in concepts:
            graph_hits = self.graph.search_related_sections(concept, limit=3)
            results["graph_results"].extend(graph_hits)
        
        # 3. SQL query (if numeric query detected)
        if self._is_numeric_query(query):
            results["sql_results"] = self._execute_sql_query(query)
        
        # 4. Combine and rank
        return self._rank_results(results)
    
    def _extract_concepts(self, query: str):
        """Simple concept extraction"""
        # For MVP: Just use important words
        stopwords = {"what", "is", "the", "a", "an", "how", "when", "where"}
        words = query.lower().split()
        return [w for w in words if w not in stopwords and len(w) > 3]
    
    def _is_numeric_query(self, query: str):
        """Check if query asks for numerical data"""
        numeric_keywords = ["average", "total", "sum", "count", "how many", "how much"]
        return any(keyword in query.lower() for keyword in numeric_keywords)
    
    def _execute_sql_query(self, query: str):
        """Execute SQL query for structured data"""
        # Simple mapping - for MVP
        if "average income" in query.lower():
            return self.db.get_summary_statistics("income")
        return []
    
    def _rank_results(self, results):
        """Combine and rank results"""
        # Simple ranking: 60% vector, 30% graph, 10% SQL
        combined = []
        
        # Add vector results with high weight
        for r in results["vector_results"][:3]:
            r["source"] = "vector"
            r["final_score"] = r["score"] * 0.6
            combined.append(r)
        
        # Add graph results
        for r in results["graph_results"][:2]:
            r["source"] = "graph"
            r["final_score"] = 0.3
            combined.append(r)
        
        # Add SQL results
        for r in results["sql_results"]:
            r["source"] = "sql"
            r["final_score"] = 0.1
            combined.append(r)
        
        return sorted(combined, key=lambda x: x.get("final_score", 0), reverse=True)
```

**Action Items:**
1. Create `backend/core/search/hybrid_search.py`
2. Test with sample queries
3. Verify all 3 search methods work

### Step 4: Create Simple FastAPI App (1-2 hours)

```python
# CREATE: backend/api/main.py

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.core.search.hybrid_search import HybridSearchEngine
import os

app = FastAPI(title="TaxGPT API", version="1.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize search engine
search_engine = HybridSearchEngine()

class Query(BaseModel):
    question: str

class SearchResponse(BaseModel):
    question: str
    results: list
    source_breakdown: dict

@app.get("/")
async def root():
    return {
        "message": "TaxGPT API",
        "status": "running",
        "version": "1.0"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/search", response_model=SearchResponse)
async def search(query: Query):
    """Hybrid search endpoint"""
    try:
        results = search_engine.search(query.question)
        
        # Count sources
        source_breakdown = {
            "vector": len([r for r in results if r.get("source") == "vector"]),
            "graph": len([r for r in results if r.get("source") == "graph"]),
            "sql": len([r for r in results if r.get("source") == "sql"]),
        }
        
        return {
            "question": query.question,
            "results": results,
            "source_breakdown": source_breakdown
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# For MVP: Simple answer endpoint without full LLM
@app.post("/answer")
async def answer(query: Query):
    """Simple answer generation without LLM (for MVP)"""
    try:
        # Get hybrid search results
        results = search_engine.search(query.question)
        
        # Simple answer: Return top result content
        if results:
            top_result = results[0]
            return {
                "question": query.question,
                "answer": top_result.get("content", "No answer found"),
                "source": top_result.get("source"),
                "metadata": top_result.get("metadata", {}),
                "all_sources": [r.get("source") for r in results]
            }
        else:
            return {
                "question": query.question,
                "answer": "No relevant information found.",
                "source": None
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**Action Items:**
1. Create `backend/api/main.py`
2. Create `backend/api/__init__.py`
3. Test endpoints: `uvicorn backend.api.main:app --reload`
4. Test with curl or Postman

### Step 5: Create Simple Test Script (30 minutes)

```python
# CREATE: test_hybrid_search.py

from backend.core.search.hybrid_search import HybridSearchEngine

def test_queries():
    """Test hybrid search with sample queries"""
    
    engine = HybridSearchEngine()
    
    test_queries = [
        "What are the filing requirements for Form 1040?",
        "How do I report capital gains?",
        "What is the standard deduction for 2023?",
        "Average income for corporations in California",
        "What deductions are available for homeowners?"
    ]
    
    print("=" * 80)
    print("TESTING HYBRID SEARCH ENGINE")
    print("=" * 80)
    
    for query in test_queries:
        print(f"\n🔍 Query: {query}")
        print("-" * 80)
        
        results = engine.search(query)
        
        print(f"Found {len(results)} results:")
        for i, result in enumerate(results[:3], 1):
            source = result.get("source", "unknown")
            score = result.get("final_score", 0)
            content = result.get("content", "")[:100]
            
            print(f"\n{i}. [{source.upper()}] Score: {score:.3f}")
            print(f"   {content}...")
        
        print("-" * 80)

if __name__ == "__main__":
    test_queries()
```

**Action Items:**
1. Create `test_hybrid_search.py` in root
2. Run tests: `python test_hybrid_search.py`
3. Verify vector + graph + SQL all working

### Step 6: Record Quick Demo Video (1 hour)

**Script:**

1. **Introduction (30 seconds)**
   - "Hi, this is my TaxGPT submission"
   - "Shows hybrid search with vector + graph approaches"

2. **Architecture (1 minute)**
   - Show diagram from README
   - Explain vector search, graph search, SQL query

3. **Data (1 minute)**
   - Show processed data files
   - Show Neo4j UI with loaded graph
   - Show vector stores

4. **Demo (2 minutes)**
   - Start API: `uvicorn backend.api.main:app`
   - Show Postman/curl requests
   - Query 1: "What are filing requirements?" (vector search)
   - Query 2: "Related tax concepts?" (graph search)
   - Query 3: "Average income in California?" (SQL query)
   - Show source breakdown (vector + graph + SQL)

5. **Code Walkthrough (30 seconds)**
   - Show hybrid_search.py
   - Explain how it combines sources

**Tools:**
- Screen recording: QuickTime (Mac) or OBS
- Show terminal + browser + Neo4j UI

---

## ✅ MVP Checklist

- [ ] Start Neo4j: `docker-compose up -d`
- [ ] Create `backend/core/search/graph_db.py`
- [ ] Load simplified graph into Neo4j
- [ ] Create `backend/core/search/vector_search.py`
- [ ] Test vector search
- [ ] Create `backend/core/search/hybrid_search.py`
- [ ] Test hybrid search
- [ ] Create `backend/api/main.py`
- [ ] Test API endpoints
- [ ] Create `test_hybrid_search.py`
- [ ] Run tests
- [ ] Record demo video
- [ ] Update README with demo instructions
- [ ] Create private GitHub repo
- [ ] Invite BE.assignment@taxgpt.com
- [ ] Submit!

---

## 📝 Updated README Section (Add This)

```markdown
## 🎬 Demo

### Running the Application

1. **Start Neo4j**
```bash
docker-compose up -d
```

2. **Start API**
```bash
uvicorn backend.api.main:app --reload
```

3. **Test Endpoints**
```bash
# Health check
curl http://localhost:8000/health

# Search
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the filing requirements for Form 1040?"}'

# Answer
curl -X POST http://localhost:8000/answer \
  -H "Content-Type: application/json" \
  -d '{"question": "What deductions are available for homeowners?"}'
```

### Demo Video

[Link to demo video] - 3-5 minute walkthrough showing:
- Architecture overview
- Hybrid search in action (vector + graph + SQL)
- Example queries and responses
- Design decisions explained
```

---

## ⏰ Time Breakdown (6-8 Hours MVP)

| Task | Time | Total |
|------|------|-------|
| 1. Graph DB Implementation | 2h | 2h |
| 2. Vector Search | 1h | 3h |
| 3. Hybrid Search | 1h | 4h |
| 4. FastAPI | 1-2h | 5-6h |
| 5. Testing | 0.5h | 5.5-6.5h |
| 6. Demo Video | 1h | 6.5-7.5h |
| 7. README & Submit | 0.5h | **7-8h** |

**Can finish today if starting now!** 🏃‍♂️

---

## 🎯 Success Criteria for MVP

✅ Neo4j running with loaded graph data  
✅ Vector search working (FAISS)  
✅ Graph search working (Neo4j Cypher)  
✅ Hybrid search combining all 3 sources  
✅ FastAPI with /search and /answer endpoints  
✅ Test script showing all working  
✅ 3-5 minute demo video  
✅ GitHub repo with invitation sent  

**This meets core requirement: "Combine vector-based AND graph-based approaches"** ✨

---

## 💪 Let's Do This!

Start with Step 1 and work through systematically. The data foundation is solid - now we just need to build the application layer.

**You've got this!** 🚀
