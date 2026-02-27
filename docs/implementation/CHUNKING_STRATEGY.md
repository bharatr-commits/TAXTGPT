# Document-Aware Chunking Strategy for PDF Ingestion

## 📚 Overview

For TaxGPT, we need **intelligent chunking** that preserves document structure, context, and semantics. This is critical for accurate retrieval and answering tax-related questions.

---

## 🎯 Three Chunking Strategies

### 1. **Content-Aware Chunking**
Chunks based on semantic meaning and content type.

**Purpose:** Preserve semantic coherence  
**Use Case:** General text, paragraphs, explanations

**Strategy:**
- Split by natural language boundaries (sentences, paragraphs)
- Maintain context within chunks
- Avoid splitting mid-sentence or mid-concept
- Overlap chunks to preserve context

**Example:**
```
Chunk 1: "For tax year 2023, the standard deduction for single filers is $13,850. 
          This amount is adjusted annually for inflation..."

Chunk 2 (with overlap): "...adjusted annually for inflation. Married couples filing 
          jointly can claim $27,700. Head of household filers..."
```

---

### 2. **Section-Aware Chunking** ⭐ CRITICAL
Chunks based on document structure (headings, sections, subsections).

**Purpose:** Preserve hierarchical structure and context  
**Use Case:** Structured documents like IRS forms, tax codes, legal documents

**Strategy:**
- Identify document hierarchy (H1, H2, H3, sections, articles)
- Keep sections together as logical units
- Preserve parent-child relationships
- Include section headers in metadata

**Example for IRS Form 1040 Instructions:**
```
Document Structure:
├── Introduction
├── Section 1: Filing Requirements
│   ├── 1.1 Who Must File
│   ├── 1.2 When to File
│   └── 1.3 Where to File
├── Section 2: Income
│   ├── 2.1 Wages and Salaries (Line 1)
│   ├── 2.2 Interest Income (Line 2b)
│   └── 2.3 Dividends (Line 3b)
└── Section 3: Deductions
    ├── 3.1 Standard Deduction
    └── 3.2 Itemized Deductions

Each section becomes a chunk with:
- Section title
- Full section content
- Parent section context
- Section number/ID
```

**Metadata for Each Chunk:**
```json
{
  "section_id": "2.1",
  "section_title": "Wages and Salaries",
  "parent_section": "Section 2: Income",
  "page_number": 15,
  "document": "i1040gi.pdf"
}
```

---

### 3. **Document-Aware Chunking** ⭐ ESSENTIAL
Chunks with full document context and cross-references.

**Purpose:** Enable accurate retrieval with full context  
**Use Case:** Legal documents, tax codes with references, interconnected content

**Strategy:**
- Maintain document metadata in every chunk
- Preserve cross-references and citations
- Track relationships between chunks
- Include document type and source

**Metadata Structure:**
```json
{
  "document_id": "irs_form_1040_2023",
  "document_type": "IRS Form Instructions",
  "document_title": "2023 Instructions for Form 1040",
  "tax_year": 2023,
  "chunk_id": "1040_section_2_1",
  "section_path": "Income > Wages and Salaries",
  "page_range": [15, 16],
  "references": ["Schedule 1", "Form W-2", "Publication 525"],
  "related_sections": ["2.2", "2.3", "8.1"]
}
```

---

## 📄 Our PDF Documents

### 1. **i1040gi.pdf** (4.2 MB)
**Type:** IRS Form 1040 General Instructions  
**Structure:** Highly structured with sections, subsections, tables  
**Chunking Strategy:** **Section-Aware + Document-Aware**

**Expected Structure:**
- Introduction / General Information
- Filing Requirements
- Income sections (Line-by-line instructions)
- Deductions and Credits
- Tax Computation
- Payments and Refunds
- Tables and Worksheets

**Chunking Approach:**
```python
# Each instruction section becomes a chunk
Chunk Example:
{
  "content": "Line 1 - Wages, Salaries, Tips, etc. Enter the total of amounts 
              shown in box 1 of all your Forms W-2. Include tips you 
              reported to your employer...",
  "metadata": {
    "section": "Income - Line 1",
    "form_line": "1",
    "document": "Form 1040 Instructions",
    "page": 15,
    "related_forms": ["W-2", "Schedule 1"],
    "keywords": ["wages", "salaries", "tips", "W-2"]
  }
}
```

---

### 2. **usc26@118-78.pdf** (17 MB)
**Type:** US Code Title 26 (Internal Revenue Code) Sections 118-78  
**Structure:** Legal document with sections, subsections, paragraphs  
**Chunking Strategy:** **Section-Aware + Document-Aware + Legal Structure**

**Expected Structure:**
- Section numbers (§ 118, § 119, etc.)
- Subsections (a), (b), (c)
- Paragraphs (1), (2), (3)
- Definitions and exceptions

**Chunking Approach:**
```python
# Each legal section with subsections
Chunk Example:
{
  "content": "§ 121. Exclusion of gain from sale of principal residence.
              (a) Exclusion. Gross income shall not include gain from the 
              sale or exchange of property if, during the 5-year period 
              ending on the date of the sale...",
  "metadata": {
    "section_number": "121",
    "section_title": "Exclusion of gain from sale of principal residence",
    "subsection": "a",
    "usc_title": "26",
    "document_type": "US Code",
    "page": 45,
    "keywords": ["principal residence", "exclusion", "gain", "sale"],
    "citations": ["§ 1034", "§ 1250"]
  }
}
```

---

### 3. **BE Assignment Email.pdf** (97 KB)
**Type:** Assignment instructions  
**Structure:** Simple email/document  
**Chunking Strategy:** **Content-Aware** (simple, might not need chunking)

---

## 🔧 Implementation Strategy

### Step 1: PDF Structure Analysis
```python
import PyPDF2
import pdfplumber
import re

def analyze_pdf_structure(pdf_path):
    """
    Analyze PDF to identify:
    - Headings (font size, bold, style changes)
    - Section numbers
    - Page breaks
    - Tables and figures
    - Cross-references
    """
    pass
```

### Step 2: Section Detection
```python
def detect_sections(text, pdf_type):
    """
    Patterns for different document types:
    
    IRS Forms:
    - "Line 1", "Line 2a", etc.
    - "Part I", "Part II"
    - "Schedule A", "Schedule B"
    
    US Code:
    - "§ 121", "§ 122"
    - "(a)", "(b)", "(c)" subsections
    - "(1)", "(2)" paragraphs
    """
    patterns = {
        'irs_form': r'(Line\s+\d+[a-z]?|Part\s+[IVX]+|Schedule\s+[A-Z])',
        'us_code': r'(§\s*\d+|^\([a-z]\)|^\(\d+\))',
        'general': r'^(Chapter|Section|Article)\s+\d+'
    }
    return sections
```

### Step 3: Intelligent Chunking
```python
def create_chunks(pdf_path, strategy='section_aware'):
    """
    Create chunks based on strategy:
    
    1. Parse PDF
    2. Detect document structure
    3. Extract sections with hierarchy
    4. Create chunks with metadata
    5. Add overlapping context
    6. Preserve cross-references
    """
    
    chunks = []
    
    for section in sections:
        chunk = {
            'id': generate_chunk_id(section),
            'content': section.text,
            'metadata': {
                'document': pdf_path,
                'section_title': section.title,
                'section_number': section.number,
                'page_start': section.page_start,
                'page_end': section.page_end,
                'parent_section': section.parent,
                'child_sections': section.children,
                'keywords': extract_keywords(section.text),
                'references': extract_references(section.text)
            },
            'embedding': None  # To be generated later
        }
        chunks.append(chunk)
    
    return chunks
```

---

## 🎯 Chunking Parameters

### Size Limits
```python
CHUNK_CONFIG = {
    'max_chunk_size': 1000,      # tokens (~750 words)
    'min_chunk_size': 100,       # tokens (~75 words)
    'overlap_size': 100,         # tokens for context preservation
    'section_max_size': 2000,    # allow larger chunks for complete sections
}
```

### Why These Sizes?
- **Max 1000 tokens:** Fits in embedding model context (most models support 512-8192 tokens)
- **Min 100 tokens:** Ensures chunks have enough context for meaningful retrieval
- **100 token overlap:** Preserves context between chunks (sentences don't get cut)
- **Section max 2000:** Keep complete sections together even if longer

---

## 📊 Chunk Quality Metrics

```python
def evaluate_chunk_quality(chunk):
    """
    Quality checks:
    1. Completeness - Does it end with complete sentence?
    2. Context - Has enough context to be understood standalone?
    3. Relevance - Contains retrievable information?
    4. Structure - Preserves document hierarchy?
    5. Metadata - Has all required metadata fields?
    """
    scores = {
        'completeness': check_sentence_completeness(chunk),
        'context': check_context_sufficiency(chunk),
        'relevance': check_information_density(chunk),
        'structure': check_hierarchy_preservation(chunk),
        'metadata': check_metadata_completeness(chunk)
    }
    return scores
```

---

## 🔍 Example: Chunking IRS Form 1040 Instructions

**Original Document Section:**
```
Line 1 - Wages, Salaries, Tips, etc.

Enter the total of amounts shown in box 1 of all your Forms W-2. Include tips 
you reported to your employer even if your employer didn't withhold tax on them. 
Also include scholarship and fellowship grants not reported on Form W-2.

If you had more than one job during 2023, combine the amounts from all your Forms 
W-2. If you're married filing jointly, include your spouse's wages with yours.

Box 1 of Form W-2 shows your pay from your employer after certain pretax deductions...
```

**Chunked Output:**
```json
{
  "chunk_id": "1040_2023_line1_main",
  "content": "Line 1 - Wages, Salaries, Tips, etc. Enter the total of amounts shown...",
  "metadata": {
    "document": "i1040gi.pdf",
    "document_title": "2023 Instructions for Form 1040",
    "section": "Income",
    "subsection": "Line 1 - Wages, Salaries, Tips",
    "form_line": "1",
    "page": 15,
    "tax_year": 2023,
    "related_forms": ["W-2", "Schedule 1"],
    "keywords": ["wages", "salaries", "tips", "box 1", "pretax deductions"],
    "chunk_type": "instruction",
    "token_count": 185
  }
}
```

---

## ✅ Best Practices

1. **Always preserve section headers** in chunk content
2. **Include parent section context** in metadata
3. **Add overlapping context** (50-100 tokens) between chunks
4. **Extract and store references** to other documents/sections
5. **Generate keywords** for faster filtering
6. **Store page numbers** for citation purposes
7. **Maintain document hierarchy** in metadata
8. **Test retrieval quality** with sample queries

---

## 🚀 Next Steps

1. **Analyze PDF structure** - Understand how our specific PDFs are organized
2. **Build section detector** - Extract hierarchical structure
3. **Implement chunking logic** - Create section-aware chunks
4. **Add metadata enrichment** - Extract keywords, references, etc.
5. **Test chunk quality** - Verify chunks make sense standalone
6. **Generate embeddings** - Create vector representations
7. **Store in ChromaDB** - With full metadata for retrieval

---

**Ready to start implementation?** Let's analyze the PDF structure first! 📄
