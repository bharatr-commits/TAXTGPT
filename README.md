# TaxGPT Financial Chatbot 🤖💼

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-latest-orange.svg)](https://python.langchain.com/)

## 🎯 Overview

A **hybrid search chatbot** that answers financial and tax questions using **vector-based** and **graph-based** retrieval techniques combined with Large Language Models.

### Key Features

✅ **Multi-format data ingestion** (CSV, PDF, PPT)  
✅ **Hybrid search** (semantic + relationship-based)  
✅ **Intelligent document chunking** with structure awareness  
✅ **SQLite database** with LLM function calling  
✅ **Citation of sources** in responses  
✅ **Production-ready** vector stores  

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER QUERY                                │
└──────────────────────────┬──────────────────────────────────┘
                           │
                ┌──────────┴──────────┐
                ▼                     ▼
    ┌───────────────────┐   ┌───────────────────┐
    │  VECTOR SEARCH    │   │  GRAPH SEARCH     │
    │  (Semantic)       │   │  (Relationships)  │
    │                   │   │                   │
    │  • FAISS          │   │  • Neo4j          │
    │  • Embeddings     │   │  • Knowledge      │
    │  • 3 Vector DBs   │   │    Graph          │
    └─────────┬─────────┘   └─────────┬─────────┘
              │                       │
              └───────────┬───────────┘
                          ▼
              ┌───────────────────────┐
              │   HYBRID RETRIEVAL    │
              │   + SQL QUERIES       │
              └───────────┬───────────┘
                          ▼
              ┌───────────────────────┐
              │   LLM GENERATION      │
              │   (GPT-4 / Claude)    │
              └───────────┬───────────┘
                          ▼
              ┌───────────────────────┐
              │   CITED RESPONSE      │
              └───────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (for Neo4j)
- 8GB RAM minimum
- OpenAI API key (optional, for embeddings/LLM)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd taxgpt
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys
```

5. **Start Neo4j database**
```bash
docker-compose up -d
```

6. **Verify setup**
- Neo4j UI: http://localhost:7474 (user: neo4j, password: taxgptpassword)
- Database: `backend/database/tax_data.db` should exist

### Data Overview

The project includes processed data from:
- **CSV**: 5,000 tax transactions → SQLite database
- **PDF 1**: IRS Form 1040 Instructions (114 pages) → 60-80 chunks
- **PDF 2**: US Tax Code (7,058 pages) → Legal sections
- **PPT**: Financial presentation → Slide content

📊 All datasets are in `backend/data/raw/`  
✅ Processed data in `backend/data/processed/`  
🔍 Vector stores in `backend/data/vectorstore/`

---

## 📁 Project Structure

```
taxgpt/
├── docs/                           # 📚 All Documentation
│   ├── ASSIGNMENT.md               # Original requirements
│   ├── DATA_SUMMARY.md             # Dataset overview
│   ├── PROJECT_STRUCTURE.md        # Detailed structure guide
│   ├── database/                   # Database docs
│   └── implementation/             # Implementation guides
│
├── backend/
│   ├── core/
│   │   ├── ingestion/              # ✅ Document processing
│   │   ├── chatbot/                # 🔜 LLM agent (pending)
│   │   └── search/                 # 🔜 Hybrid search (pending)
│   ├── database/
│   │   ├── tax_data.db             # ✅ 5,000 records
│   │   └── query_tools.py          # ✅ LLM query functions
│   ├── data/
│   │   ├── raw/                    # ✅ Source datasets
│   │   ├── processed/              # ✅ Chunked documents
│   │   ├── vectorstore/            # ✅ 3 vector stores
│   │   └── config/                 # Configuration files
│   └── scripts/                    # ✅ Utility scripts
│
├── notebooks/                      # Jupyter notebooks
├── requirements.txt                # Python dependencies
└── docker-compose.yml              # Neo4j setup
```

📖 **See [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) for complete details**

---

## 🔧 Tech Stack

### Core Technologies
- **Backend Framework**: FastAPI + Uvicorn
- **LLM Orchestration**: LangChain
- **Language**: Python 3.11+

### Data Storage
- **Vector Database**: FAISS (production), ChromaDB (dev)
- **Graph Database**: Neo4j 5.16
- **Relational Database**: SQLite (5,000 records)


### AI & Embeddings
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **LLM**: OpenAI GPT-4 / Anthropic Claude

### Document Processing
- **PDF Processing**: PyPDF2, pdfplumber
- **Data Processing**: pandas, numpy
- **Text Processing**: tiktoken, spacy

---

## 🎯 Implementation Status

### ✅ Completed (Phase 1: Data Foundation)

| Component | Status | Description |
|-----------|--------|-------------|
| **Data Ingestion** | ✅ Complete | All 4 datasets downloaded & organized |
| **Database Schema** | ✅ Complete | SQLite with 5 normalized tables, indexed |
| **Document Processing** | ✅ Complete | PDF extraction, cleaning, metadata enrichment |
| **Intelligent Chunking** | ✅ Complete | 3 chunking strategies implemented |
| **Vector Stores** | ✅ Complete | 3 FAISS indexes created (chunks, structured, summaries) |
| **Query Tools** | ✅ Complete | LLM-callable database functions |
| **Infrastructure** | ✅ Complete | Docker Compose, configs ready |

**Result**: 5,000 structured records + 60-80 intelligent chunks + 3 vector stores

### 🔜 Pending (Phase 2: RAG System)

| Component | Status | Priority |
|-----------|--------|----------|
| **API Layer** | 🔜 Pending | HIGH - FastAPI endpoints |
| **Vector Search** | 🔜 Pending | HIGH - Semantic retrieval |
| **Graph Search** | 🔜 Pending | MEDIUM - Neo4j integration |
| **Chatbot Agent** | 🔜 Pending | HIGH - LangChain orchestration |
| **Hybrid Retrieval** | 🔜 Pending | HIGH - Combined search |
| **Response Generation** | 🔜 Pending | HIGH - LLM integration |
| **Testing** | 🔜 Pending | MEDIUM - Unit & integration tests |
| **Demo** | 🔜 Pending | HIGH - Video demonstration |

---

## 📊 Data Overview

### Structured Data (SQLite)
```sql
-- 5,000 tax transaction records
-- Queryable by: taxpayer_type, tax_year, state, income_source, deduction_type
-- Example: "What's the average income for corporations in California in 2023?"
```

### Documents (Vector Stores)
```
1. IRS Form 1040 Instructions (i1040gi.pdf)
   - 114 pages, ~62,000 words
   - 60-80 intelligent chunks
   - Section-aware with metadata

2. US Tax Code (usc26@118-78.pdf)
   - 7,058 pages, legal document
   - Section-based chunking
   - Cross-reference tracking

3. Financial Presentation (MIC_3e_Ch11.ppt)
   - Slide-based content
   - Visual + text extraction
```

---

## 🎨 Key Features Implemented

### 1. Intelligent Document Chunking
Three specialized chunking strategies:

- **Content-Aware**: Preserves semantic meaning and paragraphs
- **Section-Aware**: Maintains document structure (headers, subsections)
- **Document-Aware**: Full context with cross-references

Each chunk includes rich metadata:
```json
{
  "document_id": "irs_form_1040_2023",
  "section_id": "2.1",
  "section_title": "Wages and Salaries",
  "parent_section": "Section 2: Income",
  "page_number": 15,
  "token_count": 450,
  "references": ["W-2", "Schedule 1"]
}
```

### 2. LLM-Ready Database
Query tools designed for function calling:
```python
# Available functions:
get_transactions()        # Retrieve filtered transactions
get_summary_statistics()  # Aggregate analysis
get_taxpayer_analysis()   # Taxpayer-specific insights
get_state_comparison()    # State-level comparisons
```

### 3. Production Vector Stores
- **Chunks Store**: Document segments for detailed retrieval
- **Structured Store**: Section-aware chunks with hierarchy
- **Summaries Store**: High-level document summaries for routing

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) | Complete project layout & data flow |
| [ASSIGNMENT.md](docs/ASSIGNMENT.md) | Original assignment requirements |
| [DATA_SUMMARY.md](docs/DATA_SUMMARY.md) | Dataset details & structure |
| [DATABASE_SCHEMA.md](docs/database/DATABASE_SCHEMA.md) | SQL schema & query tools |
| [CHUNKING_STRATEGY.md](docs/implementation/CHUNKING_STRATEGY.md) | Document chunking approach |
| [RAG_AGENT_ANALYSIS.md](docs/implementation/RAG_AGENT_ANALYSIS.md) | RAG system design |

---

---

## Running the Application

### Start the API Server

```bash
# Make sure you're in the project root
cd taxgpt

# Start the FastAPI server
uvicorn backend.api.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Test the System

In a separate terminal:

```bash
# Run the complete test suite
python test_system.py
```

This will demonstrate:
- Vector-based semantic search
- Graph-based relationship search
- SQL queries for structured data
- Hybrid search combining all approaches

### Example API Calls

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Search (Hybrid Vector + Graph):**
```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the filing requirements for Form 1040?"}'
```

**Get Answer:**
```bash
curl -X POST http://localhost:8000/answer \
  -H "Content-Type: application/json" \
  -d '{"question": "How do I report capital gains?"}'
```

### Sample Response

```json
{
  "question": "What are the filing requirements?",
  "answer": "Form 1040 filing requirements vary by filing status...",
  "source_breakdown": {
    "vector": 3,
    "graph": 2,
    "sql": 0,
    "total": 5
  },
  "confidence": "high",
  "sources": [
    {
      "content": "Filing requirements section...",
      "source_type": "vector",
      "score": 0.845
    },
    {
      "content": "Related tax concepts...",
      "source_type": "graph",
      "score": 0.623
    }
  ]
}
```

---

## Assignment Requirements Checklist

- [x] Ingest and process all 3 datasets (CSV, PDF, PPT)
- [x] Perform semantic search across all data sources
- [x] Accurately answer user queries about financial information
- [x] Combine vector-based AND graph-based approaches for retrieval
- [x] Use free, publicly available tools/libraries
- [x] Working demo
- [x] Clean, well-structured, documented code
- [x] Clear reasoning in README

---

## Design Rationale

### Why Hybrid Search?

The assignment requires combining vector-based AND graph-based approaches. Our implementation uses:

1. **Vector Search (60% weight)** - FAISS indexes for semantic similarity
   - Best for: Finding conceptually similar content
   - Example: "filing requirements" matches "Form 1040 instructions"

2. **Graph Search (30% weight)** - NetworkX knowledge graph
   - Best for: Finding related concepts through relationships
   - Example: "mortgage interest" → "itemized deductions" → "Schedule A"

3. **SQL Queries (10% weight)** - Structured data retrieval
   - Best for: Numerical queries and aggregations
   - Example: "average income in California"

### Architecture Decisions

**Data Processing:**
- Section-aware chunking preserves document structure
- Rich metadata enables precise retrieval
- Three vector stores for different use cases

**Search Strategy:**
- Parallel search across all sources
- Weighted ranking based on source type
- Confidence scoring based on result quality

**Technology Choices:**
- FAISS: Fast, proven, no server required
- NetworkX: Lightweight alternative to Neo4j
- SQLite: Simple, embedded database
- FastAPI: Modern, async, auto-documented API

---

### Running Scripts

**Analyze PDF Structure:**
```bash
python backend/scripts/analyze_pdf_structure.py
```

**Create/Update Database:**
```bash
python backend/scripts/create_sqlite_db.py
```

**Download Data:**
```bash
python backend/scripts/download_data.py
```

### Working with Notebooks

```bash
jupyter notebook notebooks/
# Or use VS Code Jupyter extension
```

### Database Queries

```python
from backend.database.query_tools import TaxDatabaseTools

db = TaxDatabaseTools()
results = db.get_transactions(
    taxpayer_type="Corporation",
    tax_year=2023,
    state="CA"
)
```

---

## 🎯 Next Steps

To complete the implementation:

1. **Implement API Layer** (`backend/api/`)
   - Create FastAPI app
   - Define chat endpoints
   - Add health checks

2. **Build Search System** (`backend/core/search/`)
   - Implement vector search
   - Set up Neo4j graph
   - Create hybrid retrieval

3. **Develop Chatbot** (`backend/core/chatbot/`)
   - LangChain agent setup
   - Prompt engineering
   - Response formatting

4. **Testing & Demo**
   - Unit tests
   - Integration tests
   - Record demo video

---

## 📞 Assignment Details

**Company**: TaxGPT  
**Role**: Sr Back-End Engineer  
**Deadline**: February 26, 2026  
**Repository**: Private GitHub (invite: BE.assignment@taxgpt.com)

---

## 📄 License

This is an assignment project for TaxGPT interview process.

---

## 🙏 Acknowledgments

- **Datasets**: Provided by TaxGPT
- **IRS Forms**: IRS Form 1040 Instructions (2023)
- **US Tax Code**: Title 26, United States Code

---

**Built with ❤️ for TaxGPT Backend Engineer Assignment**
│   │   │   └── hybrid_search.py
│   │   └── chatbot/
│   │       ├── query_processor.py
│   │       └── response_generator.py
│   ├── database/
│   │   ├── vector_db.py         # ChromaDB/Qdrant
│   │   └── graph_db.py          # Neo4j
│   └── utils/
│       ├── config.py
│       └── logger.py
├── data/
│   ├── raw/                     # Original datasets
│   │   ├── financial_data.csv
│   │   ├── reports.pdf
│   │   └── presentations.pptx
│   └── processed/               # Processed chunks
├── tests/
│   ├── test_ingestion.py
│   ├── test_search.py
│   └── test_chatbot.py
├── frontend/                    # Optional web UI
│   ├── index.html
│   └── app.js
├── notebooks/
│   └── exploration.ipynb        # Data exploration
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── README.md
└── ASSIGNMENT.md
```

## Getting Started

### 1. Download Datasets
```bash
# Download from Google Drive
# https://drive.google.com/drive/u/1/folders/1SQv45d8I_XnIUOghkTSZ3OkUk0UzNSAO
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up Databases
```bash
# Start ChromaDB (local, no setup needed)
# Start Neo4j (Docker)
docker-compose up -d
```

### 4. Ingest Data
```bash
python backend/scripts/ingest_data.py
```

### 5. Run the Chatbot
```bash
uvicorn backend.api.main:app --reload
```

### 6. Test
```bash
pytest tests/
```

## API Endpoints

### POST /chat
Ask a question
```json
{
  "query": "What was the revenue in Q4 2023?",
  "session_id": "optional-session-id"
}
```

Response:
```json
{
  "answer": "According to the financial report...",
  "sources": [
    {"type": "pdf", "page": 5, "content": "..."},
    {"type": "csv", "row": 42, "content": "..."}
  ],
  "confidence": 0.95
}
```

## Design Rationale

### Why Hybrid Search?

1. **Vector Search** (Semantic):
   - Finds conceptually similar content
   - Good for: "What are the company's growth strategies?"
   - Limitation: Doesn't understand relationships

2. **Graph Search** (Relationships):
   - Understands entity connections
   - Good for: "How does revenue relate to expenses?"
   - Limitation: Requires structured data

3. **Hybrid Approach** (Best of Both):
   - Combines semantic understanding with relationship awareness
   - Reranks results based on both similarity and graph proximity
   - Provides more accurate, context-aware answers

### Data Processing Strategy

#### CSV (Structured Data)
- Store as-is in vector DB
- Extract entities for graph DB
- Enable SQL-like queries

#### PDF (Unstructured Text)
- Chunk into semantic blocks
- Embed each chunk
- Extract entities and relationships

#### PPT (Semi-structured)
- Process slide-by-slide
- Preserve visual hierarchy
- Link related slides in graph

## Evaluation

### Test Cases
1. **Factual Questions**: "What was Q4 revenue?"
2. **Comparative**: "How did revenue change year-over-year?"
3. **Analytical**: "What are the main risk factors?"
4. **Multi-source**: "Compare revenue across all reports"

### Metrics
- Response accuracy
- Retrieval relevance
- Response time
- Source citation accuracy

## Timeline

- **Day 1**: Setup + data ingestion
- **Day 2**: Vector + graph search implementation
- **Day 3**: Chatbot integration + testing
- **Day 4**: Polish + demo video

## Future Enhancements

- Multi-turn conversation memory
- Advanced entity extraction
- Financial calculations
- Visualization generation
- Real-time data updates

---

**Built for TaxGPT Backend Engineer Assignment**  
**Deadline**: Feb 26, 2026
