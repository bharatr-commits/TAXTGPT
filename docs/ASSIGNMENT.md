# TaxGPT Backend Engineer Assignment

## 📋 Assignment Summary

**Role:** Sr Back-End Engineer (US/Canada)  
**Company:** TaxGPT (Co-Founder: Kash)  
**Deadline:** Feb 26, 2026 (5 days from receipt)  
**Interview:** Feb 26-28, 2026  

---

## 🎯 Task: Build a Financial Chatbot

### **Objective:**
Build a chatbot that answers financial questions using provided datasets.

### **Datasets Provided:**
Access: https://drive.google.com/drive/u/1/folders/1SQv45d8I_XnIUOghkTSZ3OkUk0UzNSAO

1. **Financial information** (CSV)
2. **Financial reports** (PDF)
3. **Financial presentations** (PPT)

---

## ✅ Requirements

### **Core Functionality:**
- [ ] Ingest and process all 3 datasets (CSV, PDF, PPT)
- [ ] Perform semantic search across all data sources
- [ ] Accurately answer user queries about financial information
- [ ] Combine **vector-based** AND **graph-based** approaches for retrieval

### **Technical Requirements:**
- Use free, publicly available tools/libraries
- Working demo
- Clean, well-structured, documented code
- Clear reasoning in README

---

## 📊 Evaluation Criteria

1. **Accuracy** - Correct, relevant answers
2. **Code Quality** - Clean, structured, documented
3. **Thought Process** - Clear design rationale in README

---

## 📤 Submission Guidelines

### **GitHub Repository:**
- [ ] Create private GitHub repo
- [ ] Invite: `BE.assignment@taxgpt.com` as collaborator
- [ ] Include full name or LinkedIn profile

### **Required Files:**
- [ ] README with:
  - Setup instructions
  - Usage guide
  - Design rationale
- [ ] Tests and evaluation datasets
- [ ] 3-5 minute demo video (highly recommended)

---

## 🚀 Implementation Plan

### **Architecture:**
```
User Query
    ↓
[Vector Search] + [Graph Search]
    ↓
Retrieve relevant documents from:
- CSV (structured financial data)
- PDF (financial reports)
- PPT (presentations)
    ↓
[LLM] Generate answer with context
    ↓
Return answer to user
```

### **Tech Stack (Suggested):**
- **Backend:** FastAPI (Python)
- **Vector DB:** Qdrant / ChromaDB / Weaviate
- **Graph DB:** Neo4j
- **Embeddings:** OpenAI / Sentence Transformers
- **LLM:** OpenAI GPT-4 / Anthropic Claude
- **Document Processing:** PyPDF2, python-pptx, pandas
- **Search:** Hybrid search (vector + graph)

### **Key Components:**
1. **Data Ingestion Pipeline**
   - CSV parser
   - PDF extractor
   - PPT parser
   - Store in vector DB + graph DB

2. **Hybrid Search Engine**
   - Vector search for semantic similarity
   - Graph search for relationships
   - Combine results

3. **Chatbot API**
   - FastAPI endpoints
   - Query processing
   - Response generation

4. **Frontend (Optional but impressive)**
   - Simple web UI
   - Chat interface

---

## 📅 Timeline

**Day 1 (Today - Feb 23):**
- Download datasets
- Design architecture
- Set up project structure

**Day 2 (Feb 24):**
- Build data ingestion pipeline
- Process all 3 datasets
- Store in vector + graph DB

**Day 3 (Feb 25):**
- Implement hybrid search
- Build chatbot API
- Test accuracy

**Day 4 (Feb 26 - Deadline Day):**
- Write tests
- Create README
- Record demo video
- Submit by morning

---

## 🎥 Demo Video Content

**3-5 minutes covering:**
1. Quick architecture overview
2. Show data ingestion
3. Demo chatbot answering questions
4. Show vector + graph search working
5. Explain design decisions

---

## 📧 Contact

Questions: BE.assignment@taxgpt.com  
(Include your full name in email)

---

## ✨ Bonus Points (Optional)

- Real-time streaming responses
- Interactive visualizations
- Multi-turn conversations
- Citation of sources
- Performance metrics dashboard
- Docker deployment

---

## 🔗 Links

- Job Description: https://www.taxgpt.com/careers/sr-back-end-engineer-us-canada
- Datasets: https://drive.google.com/drive/u/1/folders/1SQv45d8I_XnIUOghkTSZ3OkUk0UzNSAO
- Kash's LinkedIn: https://www.linkedin.com/in/chkashifali/
- Kash's Twitter: https://x.com/ChKashifAli

---

**Let's build this! 🚀**
