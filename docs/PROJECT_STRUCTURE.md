# TaxGPT Project Structure

## 📁 Complete Directory Layout

```
taxgpt/
├── 📄 Root Configuration
│   ├── README.md                           # Project overview & quick start
│   ├── requirements.txt                    # Python dependencies
│   ├── docker-compose.yml                  # Neo4j database setup
│   ├── .env.example                        # Environment variables template
│   └── .gitignore                          # Git ignore patterns
│
├── 📂 docs/                                # All Documentation
│   ├── ASSIGNMENT.md                       # Original assignment brief
│   ├── DATA_SUMMARY.md                     # Dataset overview & structure
│   │
│   ├── database/                           # Database Documentation
│   │   ├── DATABASE_SCHEMA.md              # SQLite schema & query tools
│   │   ├── DATABASE_COMPLETE.md            # Database implementation status
│   │   └── schemas/                        # Data schemas
│   │       └── CSV_SCHEMA.md               # CSV data structure
│   │
│   └── implementation/                     # Implementation Guides
│       ├── CHUNKING_COMPLETE.md            # Chunking analysis results
│       ├── CHUNKER_IMPLEMENTATION_SUMMARY.md
│       ├── SECTION_AWARE_CHUNKING_COMPLETE.md
│       ├── CHUNKING_STRATEGY.md            # Document chunking strategy
│       ├── PDF_ANALYSIS_SUMMARY.md         # PDF structure analysis
│       └── RAG_AGENT_ANALYSIS.md           # RAG system design
│
├── 📂 backend/                             # Backend Application
│   ├── core/                               # Core Business Logic
│   │   ├── ingestion/                      # ✅ Document Processing
│   │   │   ├── pdf_text_cleaner.py         # PDF text cleaning
│   │   │   ├── section_aware_chunker.py    # Intelligent chunking
│   │   │   ├── structure_based_chunker.py  # Structure detection
│   │   │   └── __pycache__/
│   │   │
│   │   ├── chatbot/                        # 🔜 Chatbot Logic (empty)
│   │   │   ├── agent.py                    # Main agent orchestrator
│   │   │   ├── prompts.py                  # System prompts
│   │   │   └── response_generator.py       # Response formatting
│   │   │
│   │   └── search/                         # 🔜 Search Implementations (empty)
│   │       ├── vector_search.py            # Semantic search
│   │       ├── graph_search.py             # Graph-based search
│   │       └── hybrid_search.py            # Combined retrieval
│   │
│   ├── database/                           # ✅ Database Layer
│   │   ├── tax_data.db                     # SQLite database (5,000 records)
│   │   ├── query_tools.py                  # LLM-callable query functions
│   │   └── __pycache__/
│   │
│   ├── data/                               # Data & Configuration
│   │   ├── raw/                            # ✅ Source Datasets
│   │   │   ├── tax_data.csv                # 586 KB - Financial data
│   │   │   ├── i1040gi.pdf                 # 4.2 MB - IRS Form 1040
│   │   │   ├── usc26@118-78.pdf            # 17 MB - US Tax Code
│   │   │   ├── MIC_3e_Ch11.ppt.pdf         # 1.2 MB - Presentation
│   │   │   └── BE Assigenment Email*.pdf   # Assignment emails
│   │   │
│   │   ├── processed/                      # ✅ Processed Data
│   │   │   ├── i1040gi_chunks.json         # Chunked documents
│   │   │   ├── i1040gi_chunks_structured.json
│   │   │   ├── i1040gi_cleaned_text.txt    # Cleaned text
│   │   │   ├── sample_chunks.json          # Sample chunks
│   │   │   ├── document_summaries.json     # Document summaries
│   │   │   ├── tax_knowledge_graph.json    # Knowledge graph data
│   │   │   └── tax_data.db                 # Processed database
│   │   │
│   │   ├── vectorstore/                    # ✅ Vector Databases
│   │   │   ├── chunks_vectorstore_structured/
│   │   │   │   ├── index.faiss             # FAISS index
│   │   │   │   └── index.pkl               # Metadata
│   │   │   ├── production/                 # Production vector store
│   │   │   │   ├── index.faiss
│   │   │   │   └── index.pkl
│   │   │   └── summaries_vectorstore/      # Document summaries
│   │   │       ├── index.faiss
│   │   │       └── index.pkl
│   │   │
│   │   └── config/                         # Configuration Files
│   │       ├── orchestration_config.json    # Agent orchestration
│   │       ├── production_retrieval_config.json
│   │       └── routing_config.json          # Query routing
│   │
│   └── scripts/                            # ✅ Utility Scripts
│       ├── analyze_pdf_structure.py        # PDF structure analyzer
│       ├── create_sqlite_db.py             # Database creation
│       └── download_data.py                # Data download utility
│
└── 📂 notebooks/                           # Jupyter Notebooks
    ├── 01_data_exploration.ipynb           # Data exploration
    ├── 02_rag_agent_implementation.ipynb   # RAG implementation
    └── reference_rag_agent.ipynb           # Reference implementation
```

---

## 📊 Data Flow

```
1. RAW DATA (backend/data/raw/)
   ├── tax_data.csv
   ├── i1040gi.pdf
   ├── usc26@118-78.pdf
   └── MIC_3e_Ch11.ppt.pdf
   
2. PROCESSING (backend/core/ingestion/)
   ├── PDF text extraction & cleaning
   ├── Section-aware chunking
   └── Metadata enrichment
   
3. STORAGE (backend/data/processed/)
   ├── SQLite database (structured data)
   ├── JSON chunks (document chunks)
   └── Vector stores (embeddings)
   
4. RETRIEVAL (backend/core/search/)
   ├── Vector search (semantic)
   ├── Graph search (relationships)
   └── Hybrid combination
   
5. GENERATION (backend/core/chatbot/)
   └── LLM-powered responses
```

---

## ✅ Implementation Status

### Completed Components

- ✅ **Data Ingestion**
  - All datasets downloaded and organized
  - CSV → SQLite conversion (5,000 records)
  - PDF text extraction and cleaning
  - Section-aware chunking with rich metadata

- ✅ **Database Layer**
  - SQLite schema with 5 normalized tables
  - Query tools for LLM function calling
  - Indexed for efficient retrieval

- ✅ **Document Processing**
  - PDF structure analysis
  - Intelligent chunking (3 strategies)
  - Vector embeddings created
  - Document summaries generated

- ✅ **Infrastructure**
  - Docker Compose for Neo4j
  - Configuration files ready
  - Development environment setup

### Pending Components

- 🔜 **API Layer** (backend/api/)
  - FastAPI application
  - REST endpoints
  - Request/response models

- 🔜 **Chatbot Engine** (backend/core/chatbot/)
  - Agent orchestration
  - Query understanding
  - Response generation

- 🔜 **Search System** (backend/core/search/)
  - Vector search implementation
  - Graph search with Neo4j
  - Hybrid retrieval logic

- 🔜 **Testing**
  - Unit tests
  - Integration tests
  - Evaluation datasets

---

## 🔧 Technology Stack

| Layer | Technology | Status |
|-------|-----------|--------|
| **Backend** | FastAPI, Python 3.11+ | ⏳ Setup |
| **LLM Framework** | LangChain | ⏳ Setup |
| **Vector DB** | ChromaDB, FAISS | ✅ Created |
| **Graph DB** | Neo4j 5.16 | ✅ Docker |
| **SQL DB** | SQLite | ✅ Created |
| **Embeddings** | Sentence Transformers | ✅ Used |
| **Document Processing** | PyPDF2, pdfplumber | ✅ Implemented |
| **LLM** | OpenAI GPT-4 / Claude | ⏳ Integration |

---

## 📝 Key Files Reference

### Configuration
- `requirements.txt` - Python dependencies
- `docker-compose.yml` - Neo4j setup
- `.env.example` - Environment variables

### Core Implementation
- `backend/core/ingestion/section_aware_chunker.py` - Chunking logic
- `backend/database/query_tools.py` - Database query functions
- `backend/scripts/analyze_pdf_structure.py` - PDF analyzer

### Documentation
- `docs/ASSIGNMENT.md` - Project requirements
- `docs/DATA_SUMMARY.md` - Dataset overview
- `docs/database/DATABASE_SCHEMA.md` - Database documentation
- `docs/implementation/CHUNKING_STRATEGY.md` - Chunking approach

### Data
- `backend/data/raw/` - Original datasets
- `backend/data/processed/` - Processed data
- `backend/database/tax_data.db` - Main database

---

## 🚀 Next Steps

1. **Implement API Layer**
   - Create FastAPI application
   - Define endpoints for chat and query
   - Add health checks

2. **Build Search System**
   - Implement vector search
   - Set up Neo4j graph database
   - Create hybrid retrieval logic

3. **Develop Chatbot Engine**
   - Agent orchestration with LangChain
   - Prompt engineering
   - Response formatting

4. **Testing & Evaluation**
   - Create test datasets
   - Implement evaluation metrics
   - Performance benchmarking

5. **Demo & Documentation**
   - Record demo video
   - Complete README
   - Add usage examples

---

## 📞 Project Contact

**Assignment:** TaxGPT Backend Engineer  
**Deadline:** February 26, 2026  
**Repository:** Private GitHub repo (invite BE.assignment@taxgpt.com)
