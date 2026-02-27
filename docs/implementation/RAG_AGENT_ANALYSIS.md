# 🎯 Sophisticated RAG Agent Architecture Analysis

## 📚 Reference: Harry Potter RAG Agent

### Overview
This analysis breaks down a production-grade RAG agent implementation to adapt for **TaxGPT**.

---

## 🏗️ Core Architecture Components

### 1. **Multi-Level Vector Stores** (3 Separate FAISS Stores)

```python
# They create 3 separate vector stores:
1. chunks_vector_store          # Fine-grained chunks (1000 tokens, 200 overlap)
2. chapter_summaries_vector_store # High-level chapter summaries
3. book_quotes_vectorstore       # Specific quotes/references
```

**Why 3 Stores?**
- **Chunks**: Detailed information retrieval
- **Summaries**: High-level context, chapter navigation
- **Quotes**: Specific references, exact citations

**TaxGPT Adaptation:**
```python
1. tax_chunks_vectorstore        # Section-aware chunks (what we built!)
2. document_summaries_vectorstore # PDF/form summaries
3. sql_metadata_vectorstore       # Searchable SQL schema/examples
```

---

### 2. **Question Preprocessing Pipeline**

#### a) **Question Anonymization**
```python
class AnonymizeQuestion(BaseModel):
    anonymized_question: str
    mapping: dict  # Original entities -> Variables
    explanation: str
```

**Purpose:**
- Converts "Who is Harry Potter?" → "Who is <PERSON_1>?"
- Improves retrieval generalization
- De-anonymizes results before returning

**TaxGPT Adaptation:**
```python
# Anonymize specific values:
"What's the tax for Corporation ABC in 2023?" 
→ "What's the tax for <TAXPAYER_1> in <YEAR_1>?"

# Mapping: {"<TAXPAYER_1>": "Corporation ABC", "<YEAR_1>": "2023"}
```

#### b) **Question Rewriting**
```python
class RewriteQuestion(BaseModel):
    rewritten_question: str
    explanation: str
```

**Purpose:**
- Optimizes questions for vector search
- "What's Line 1 about?" → "What are the instructions and requirements for reporting wage income on Line 1 of Form 1040?"

---

### 3. **Plan-Execute Agent Pattern** 🎯

**Core Concept:** Break complex questions into sub-tasks

```python
class PlanExecute(TypedDict):
    question: str
    plan: List[str]              # List of steps
    past_steps: List[str]        # Completed steps
    aggregated_context: str      # Context from all steps
    tool: str                    # Current tool being used
    response: str                # Final answer
```

**Example Planning:**
```
Question: "What class does the professor who helped the villain teach?"

Plan:
1. Identify the villain in the story
2. Find which professor helped the villain
3. Determine what class that professor teaches
4. Return the final answer
```

**TaxGPT Example:**
```
Question: "What's the average tax for Corporations in NY who claimed Schedule C deductions?"

Plan:
1. Query SQL: Get Corporations in NY with Schedule C deductions
2. Calculate average tax from results
3. Retrieve context: What is Schedule C about?
4. Combine SQL results + context → Final answer
```

---

### 4. **Tool Router** 🛠️

```python
class TasksHandler(BaseModel):
    tool: str  # "Tool_A", "Tool_B", "Tool_C"
    query_to_retrieve_or_answer: str
    explanation: str
```

**Tools Available:**
- **Tool A**: Retrieve from chunks (detailed info)
- **Tool B**: Retrieve from summaries (high-level)
- **Tool C**: Retrieve from quotes (specific refs)

**Decision Logic:**
- Detailed question → Tool A (chunks)
- Chapter-level question → Tool B (summaries)
- Exact quote/citation → Tool C (quotes)

**TaxGPT Adaptation:**
```python
class TaxToolRouter(BaseModel):
    tool: str  # "SQL", "VectorDB_Chunks", "VectorDB_Summaries"
    query: str
    explanation: str

# Tools:
- SQL Tool: Structured data queries (transactions, stats)
- VectorDB Chunks: Detailed tax instructions (line-by-line)
- VectorDB Summaries: High-level form/document overviews
```

---

### 5. **Qualitative Retrieval Workflow** 🔍

**Multi-Step Retrieval Process:**

```python
# Step 1: Retrieve raw context
retrieve_context_per_question()

# Step 2: Filter relevant content
keep_only_relevant_content()  # Removes noise

# Step 3: Check relevance
is_content_relevant()  # Binary check

# Step 4: Rewrite query if needed
rewrite_question()  # Optimize for better retrieval

# Step 5: Re-retrieve with better query
retrieve_context_per_question()

# Step 6: Answer from context
answer_question_from_context()
```

**Quality Gates:**
- **Relevance Check**: Is retrieved content relevant?
- **Grounding Check**: Is answer grounded in context?
- **Completeness Check**: Can question be fully answered?

---

### 6. **LangGraph State Machine** 🔄

```python
# Define state
class QualitativeRetievalAnswerGraphState(TypedDict):
    question: str
    context: str
    answer: str

# Create workflow
workflow = StateGraph(QualitativeRetievalAnswerGraphState)

# Add nodes (functions)
workflow.add_node("retrieve_context", retrieve_context)
workflow.add_node("filter_content", keep_relevant_content)
workflow.add_node("answer_question", answer_from_context)

# Add edges (transitions)
workflow.set_entry_point("retrieve_context")
workflow.add_edge("retrieve_context", "filter_content")

# Conditional edges (routing logic)
workflow.add_conditional_edges(
    "filter_content",
    is_relevant_check,
    {
        "relevant": "answer_question",
        "not_relevant": "rewrite_question"
    }
)
```

**Visualization:**
```
                      START
                        ↓
                  Anonymize Question
                        ↓
                   Create Plan
                        ↓
                  Break Down Plan
                        ↓
                De-anonymize Plan
                        ↓
              ┌─────────┴─────────┐
              ↓                   ↓
       Task Handler         Can Answer?
              ↓                   ↓
    ┌─────────┼─────────┐       YES → Answer
    ↓         ↓         ↓         ↓
  Tool A   Tool B   Tool C       END
 (Chunks) (Summaries) (Quotes)
    │         │         │
    └─────────┴─────────┘
              ↓
      Aggregate Context
              ↓
        Execute Next Step
              ↓
         Re-plan if needed
              ↓
            Answer
```

---

## 🎯 Key Techniques

### 1. **Chain-of-Thought Prompting**

```python
question_answer_cot_prompt = """
Examples of Chain-of-Thought Reasoning

Example 1:
Context: Mary is taller than Jane. Jane is shorter than Tom.
Question: Who is the tallest?
Reasoning Chain:
1. Mary is taller than Jane
2. Jane is shorter than Tom
3. So Tom is taller than Jane
4. Mary > Jane, Tom > Jane
5. Need to compare Mary and Tom...
"""
```

**TaxGPT Application:**
```
Question: What's the total tax for Corporations in NY?
Reasoning:
1. Need to filter taxpayer_type = 'Corporation'
2. Need to filter state = 'NY'
3. Need to sum total_tax column
4. SQL: SELECT SUM(total_tax) FROM tax_transactions WHERE...
```

### 2. **Hallucination Detection**

```python
class IsGroundedOnFacts(BaseModel):
    grounded_on_facts: bool
    explanation: str

# Check if answer is grounded in retrieved context
is_grounded_chain.invoke({
    "context": retrieved_docs,
    "answer": generated_answer
})
```

**If hallucination detected → Regenerate answer**

### 3. **Completeness Check**

```python
class CanBeAnswered(BaseModel):
    can_be_answered: bool
    explanation: str

# Before answering, check if context is sufficient
if not can_be_answered:
    # Retrieve more context or replan
```

### 4. **Re-planning Loop**

```python
# If answer not found:
1. Analyze what went wrong
2. Update plan with new steps
3. Execute updated plan
4. Repeat until answer found or max iterations
```

---

## 🔧 Implementation Stack

```python
# Core Libraries
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq  # Fast inference
from langchain.vectorstores import FAISS
from langchain.embeddings import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains.summarize import load_summarize_chain
from langchain_core.pydantic_v1 import BaseModel, Field
from langgraph.graph import StateGraph, END

# Models Used
- GPT-3.5-Turbo: Fast tasks, summarization
- GPT-4: Complex reasoning, planning
- Llama3-70B (Groq): Fast, cheap validation checks
```

---

## 📊 TaxGPT Implementation Plan

### Phase 1: Multi-Level Vector Stores

```python
# 1. Tax Chunks Vector Store (DONE! ✅)
- Use our section-aware chunker
- 800 tokens, 100 overlap
- Rich metadata (section, form, line, keywords)

# 2. Document Summaries Vector Store (NEW)
- Create summaries for each PDF
- Summary per major section
- Store: {"doc": "Form 1040", "section": "Schedule A", "summary": "..."}

# 3. SQL Metadata Vector Store (NEW)
- Embed query_tools.py function descriptions
- Embed database schema
- Enable: "Find me the function to get top transactions"
```

### Phase 2: Question Processing

```python
# 1. Question Classifier
class QuestionType(BaseModel):
    type: str  # "SQL", "Document", "Hybrid"
    confidence: float
    reasoning: str

# Examples:
"What's the average tax for Corporations?" → SQL
"What is Schedule A about?" → Document
"What's the average tax and what is Schedule A?" → Hybrid

# 2. Question Rewriter
"What's Line 1?" → "What are the instructions for reporting wage income on Line 1 of Form 1040?"

# 3. Question Anonymizer (Optional)
"What's Corp ABC's tax?" → "What's <TAXPAYER_1>'s tax?"
```

### Phase 3: Tool Router

```python
class TaxToolRouter:
    def route_query(self, question: str) -> str:
        """
        Routes query to appropriate tool:
        - SQL: Structured data queries
        - Chunks: Detailed instructions
        - Summaries: High-level overviews
        """
        # Classify question
        # Return tool name
        pass

# Tools:
1. SQLTool: Execute queries from query_tools.py
2. ChunksRetriever: Retrieve from tax_chunks_vectorstore
3. SummariesRetriever: Retrieve from summaries_vectorstore
```

### Phase 4: Plan-Execute Agent

```python
class TaxAgentState(TypedDict):
    question: str
    plan: List[str]
    past_steps: List[str]
    sql_results: dict
    document_context: str
    aggregated_context: str
    answer: str

# Example Flow:
Question: "What's the average tax for Corporations in NY who claimed Schedule C deductions?"

Plan:
1. [SQL] Query: Get Corporations in NY with deduction_type='Schedule C'
2. [SQL] Calculate: Average of total_tax column
3. [Document] Retrieve: What is Schedule C about?
4. [Answer] Combine SQL + context → final answer

# Agent executes each step, aggregates results
```

### Phase 5: Quality Checks

```python
# 1. Relevance Check
def is_relevant(query: str, retrieved_docs: str) -> bool:
    """Check if retrieved docs are relevant to query"""

# 2. Grounding Check
def is_grounded(answer: str, context: str) -> bool:
    """Check if answer is grounded in context (no hallucinations)"""

# 3. Completeness Check
def can_be_answered(query: str, context: str) -> bool:
    """Check if we have enough context to answer"""

# Loop until all checks pass
```

---

## 🎯 Key Takeaways for TaxGPT

### ✅ What to Adopt:

1. **Multi-Level Vector Stores**
   - Chunks for detail
   - Summaries for overview
   - SQL metadata for structured queries

2. **Plan-Execute Pattern**
   - Break complex questions into steps
   - Route each step to appropriate tool
   - Aggregate results

3. **Quality Checks**
   - Relevance: Is this the right info?
   - Grounding: Is answer factual?
   - Completeness: Do we have enough context?

4. **LangGraph State Machine**
   - Clear state transitions
   - Conditional routing
   - Easy debugging/visualization

5. **Question Preprocessing**
   - Rewrite for better retrieval
   - Classify question type
   - Route to appropriate tool

### ❌ What to Skip/Simplify:

1. **Anonymization** (Probably not needed for tax data)
2. **Book Quotes Store** (We don't need exact quote matching)
3. **Chapter Summaries** (We have document summaries instead)

---

## 🚀 Implementation Roadmap

### Week 1: Foundation
```python
✅ DONE: Section-aware chunking with metadata
□ TODO: Create document summaries
□ TODO: Store chunks in ChromaDB/FAISS
□ TODO: Store summaries in separate collection
```

### Week 2: Agent Core
```python
□ TODO: Implement question classifier
□ TODO: Implement tool router
□ TODO: Create SQL tool wrapper
□ TODO: Create vector retrieval tools
```

### Week 3: Quality & Planning
```python
□ TODO: Implement plan-execute agent
□ TODO: Add relevance checks
□ TODO: Add grounding checks
□ TODO: Add re-planning loop
```

### Week 4: Integration & Testing
```python
□ TODO: Build LangGraph workflow
□ TODO: Create FastAPI endpoints
□ TODO: Test with sample queries
□ TODO: Optimize and deploy
```

---

## 📝 Sample TaxGPT Agent Flow

```python
# User Query
question = "What's the average tax for Corporations in NY who claimed Schedule C deductions in 2023?"

# 1. Question Classification
classifier_result = {
    "type": "Hybrid",  # Needs SQL + Document context
    "reasoning": "Requires database query + explanation of Schedule C"
}

# 2. Planning
plan = [
    "Query SQL: Get all Corporation transactions in NY with Schedule C deductions in 2023",
    "Calculate average tax from query results",
    "Retrieve document context: What is Schedule C?",
    "Combine SQL results with Schedule C explanation",
    "Generate final answer"
]

# 3. Execution
# Step 1: SQL Query
sql_tool.execute("compare_states", filters={"taxpayer_type": "Corporation", ...})
# Result: 47 transactions, avg_tax = $52,341

# Step 2: Document Retrieval
chunks = vectorstore.similarity_search("Schedule C deductions")
# Retrieved: "Schedule C is used to report income from business..."

# Step 3: Answer Generation
answer = llm.generate(f"""
Based on SQL query: 47 Corporation transactions in NY with Schedule C deductions
Average tax: $52,341

Context: {chunks}

Question: {question}
Answer:
""")

# 4. Quality Checks
is_grounded = check_grounding(answer, chunks)  # True
is_complete = check_completeness(question, answer)  # True

# 5. Return Final Answer
return answer
```

---

## 🎯 Next Steps

1. **Review this document** - Understand all components
2. **Create document summaries** - For PDF overviews
3. **Build tool router** - Route questions to SQL vs VectorDB
4. **Implement simple agent** - Single-step execution first
5. **Add quality checks** - Relevance, grounding, completeness
6. **Upgrade to plan-execute** - Multi-step reasoning
7. **Test and iterate** - Refine based on results

---

**Architecture Inspiration:** Harry Potter RAG Agent  
**TaxGPT Adaptation:** Custom for tax compliance use case  
**Goal:** Production-grade RAG agent with hybrid SQL + VectorDB retrieval

Let's build this! 🚀
