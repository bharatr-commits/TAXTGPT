"""
Structure-Based PDF Chunker for IRS Documents

This chunker splits ONLY on structural boundaries:
- Section headings (e.g., "Standard Deduction", "Line 1", "Schedule A")
- Part headers (e.g., "Part I", "Part II")
- Table boundaries
- Major topic changes

NEVER splits:
- Mid-sentence
- Mid-paragraph
- Within rule explanations
- Within tables

This ensures logical coherence and accurate retrieval.
"""

import pdfplumber
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import hashlib


@dataclass
class ChunkMetadata:
    """Metadata for each structural chunk"""
    document_id: str
    document_name: str
    document_type: str
    
    # Structure info
    section_title: str
    section_type: str  # "heading", "line_instruction", "part", "schedule", "standard_deduction", etc.
    section_number: Optional[str] = None
    
    # Semantic classification
    rule_type: str = "general"  # "deduction_rule", "credit_rule", "filing_requirement", "line_instruction"
    topic: str = ""  # High-level topic like "Standard Deduction", "Child Tax Credit"
    
    # Location
    page_number: int = 0
    page_start: int = 0
    page_end: int = 0
    
    # Content properties
    token_count: int = 0
    char_count: int = 0
    sentence_count: int = 0
    has_table: bool = False
    has_amounts: bool = False  # Contains dollar amounts or numbers
    
    # Tax-specific
    form_number: Optional[str] = None
    line_number: Optional[str] = None
    schedule_name: Optional[str] = None
    tax_year: Optional[int] = None
    
    # Relationships
    related_forms: List[str] = None
    keywords: List[str] = None
    
    # Processing
    chunk_id: str = ""
    chunk_index: int = 0
    created_at: str = ""
    
    def __post_init__(self):
        if self.related_forms is None:
            self.related_forms = []
        if self.keywords is None:
            self.keywords = []
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


@dataclass
class Chunk:
    """Document chunk with content and metadata"""
    chunk_id: str
    content: str
    metadata: ChunkMetadata
    
    def to_dict(self) -> Dict:
        return {
            'chunk_id': self.chunk_id,
            'content': self.content,
            'metadata': asdict(self.metadata)
        }


class StructureDetector:
    """Detects structural elements in IRS documents"""
    
    # SEMANTIC HEADING PATTERNS - Real topic sections, not procedural steps
    SEMANTIC_HEADING_PATTERNS = [
        # Major topic headings (What's New, Reminders, etc.)
        (r'^(What\'?s\s+New)', 'topic_heading'),
        (r'^(Reminders?)', 'topic_heading'),
        (r'^(Future\s+Developments?)', 'topic_heading'),
        (r'^(General\s+Instructions?)', 'topic_heading'),
        
        # Standard deduction - THE KEY SECTION
        (r'(Standard\s+Deduction.*(?:Increased|Amount|Chart))', 'standard_deduction'),
        (r'(Your\s+Standard\s+Deduction)', 'standard_deduction'),
        
        # Filing information
        (r'(Filing\s+Status)', 'filing_info'),
        (r'(When\s+(?:Must|To|Should)\s+(?:You|I)\s+File)', 'filing_info'),
        (r'(Due\s+Date)', 'filing_info'),
        
        # Form sections
        (r'^(Line\s+\d+[a-z]?)\b(?!.*(?:Enter|Otherwise))', 'line_instruction'),
        (r'^(Part\s+[IVX]+)\s+', 'part'),
        (r'^(Schedule\s+[A-Z])\b', 'schedule'),
        
        # Income and deductions
        (r'(Income\s+Types?)', 'income_section'),
        (r'(Deductions?)', 'deduction_section'),
        (r'(Credits?)', 'credit_section'),
        (r'(Adjustments?\s+to\s+Income)', 'adjustment_section'),
        
        # Tax computation
        (r'(Tax\s+(?:Computation|Table|Calculation))', 'tax_computation'),
        (r'(Child\s+Tax\s+Credit)', 'credit_section'),
        (r'(Earned\s+Income\s+Credit)', 'credit_section'),
    ]
    
    # PROCEDURAL PATTERNS - These are NOT semantic headings, just instructions
    PROCEDURAL_PATTERNS = [
        r'^(Otherwise,?\s+)',
        r'^(Enter\s+)',
        r'^(If\s+)',
        r'^(Add\s+)',
        r'^(Subtract\s+)',
        r'^(below\s+that\s+applies)',
    ]
    
    # Table indicators
    TABLE_INDICATORS = [
        'Filing Status',
        'Standard Deduction',
        'Tax Table',
        'Worksheet',
        '—',  # Em dash often used in tables
        'If.*then',
        'Amount',
        'Column',
    ]
    
    @classmethod
    def is_heading(cls, line: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Check if line is a SEMANTIC heading (real topic section), not procedural instruction.
        Returns: (is_heading, heading_type, section_number)
        """
        line = line.strip()
        
        # Empty lines are not headings
        if not line or len(line) < 3:
            return False, None, None
        
        # REJECT procedural instructions (these are NOT headings)
        for proc_pattern in cls.PROCEDURAL_PATTERNS:
            if re.match(proc_pattern, line, re.IGNORECASE):
                return False, None, None
        
        # Check SEMANTIC heading patterns (real topic sections)
        for pattern, heading_type in cls.SEMANTIC_HEADING_PATTERNS:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                section_title = match.group(1) if match.groups() else line
                return True, heading_type, section_title
        
        # Additional heuristic: Bold/prominent text (all caps, short, topic-like)
        # But NOT if it's an instruction word
        instruction_words = ['enter', 'add', 'subtract', 'multiply', 'go to', 'see', 'if', 'otherwise']
        line_lower = line.lower()
        
        if not any(word in line_lower for word in instruction_words):
            # Short lines (< 100 chars) that are all caps or title case with period
            if len(line) < 100:
                if line.isupper() and len(line.split()) >= 3:
                    return True, 'topic_heading', line
                elif line.endswith('.') and len(line.split()) >= 4 and line[0].isupper():
                    return True, 'topic_heading', line
        
        return False, None, None
    
    @classmethod
    def is_table_context(cls, text: str) -> bool:
        """Check if text is part of a table"""
        for indicator in cls.TABLE_INDICATORS:
            if indicator.lower() in text.lower():
                return True
        return False
    
    @classmethod
    def extract_amounts(cls, text: str) -> List[str]:
        """Extract dollar amounts and numbers from text"""
        # Match patterns like $12,950 or 12,950 or 12950
        amounts = re.findall(r'\$?[\d,]+(?:\.\d{2})?', text)
        return [a for a in amounts if len(a) > 2]  # Filter out small numbers
    
    @classmethod
    def extract_keywords(cls, text: str) -> List[str]:
        """Extract tax-related keywords"""
        keywords = []
        
        tax_terms = [
            'deduction', 'credit', 'income', 'wages', 'filing status',
            'schedule', 'itemized', 'standard deduction', 'adjusted gross income',
            'AGI', 'tax table', 'withholding', 'refund', 'married filing jointly',
            'head of household', 'single', 'qualifying widow',
        ]
        
        text_lower = text.lower()
        for term in tax_terms:
            if term in text_lower:
                keywords.append(term)
        
        return list(set(keywords))


class StructureBasedChunker:
    """
    Chunks documents based on logical structure only.
    No fixed token limits - sections determine chunk boundaries.
    """
    
    def __init__(self, pdf_path: str):
        self.pdf_path = Path(pdf_path)
        self.document_type = self._detect_document_type()
        self.document_id = self._generate_document_id()
    
    def _detect_document_type(self) -> str:
        """Detect document type from filename"""
        filename = self.pdf_path.name.lower()
        if '1040' in filename or 'i1040' in filename:
            return 'IRS_Form_1040_Instructions'
        return 'Tax_Document'
    
    def _generate_document_id(self) -> str:
        """Generate unique document ID"""
        return hashlib.md5(str(self.pdf_path).encode()).hexdigest()[:12]
    
    def _generate_chunk_id(self, chunk_index: int) -> str:
        """Generate unique chunk ID"""
        base = f"{self.document_id}_chunk_{chunk_index}"
        return hashlib.md5(base.encode()).hexdigest()[:16]
    
    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count (1 token ≈ 4 characters)"""
        return len(text) // 4
    
    def _count_sentences(self, text: str) -> int:
        """Count sentences (rough estimate)"""
        return len(re.findall(r'[.!?]+', text))
    
    def chunk_pdf(self, max_pages: Optional[int] = None) -> List[Chunk]:
        """
        Main chunking method - splits ONLY on structural boundaries.
        """
        print(f"\n{'='*80}")
        print(f"🔪 STRUCTURE-BASED CHUNKING: {self.pdf_path.name}")
        print(f"{'='*80}")
        print(f"Strategy: Split ONLY on section headings (never mid-sentence)")
        print(f"Document Type: {self.document_type}\n")
        
        chunks = []
        
        with pdfplumber.open(self.pdf_path) as pdf:
            total_pages = len(pdf.pages) if max_pages is None else min(max_pages, len(pdf.pages))
            
            # Accumulate content across pages
            current_section = {
                'content_lines': [],
                'title': '',
                'type': 'content',
                'section_number': None,
                'page_start': 1,
                'page_end': 1,
                'has_table': False
            }
            
            for page_num in range(total_pages):
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if not text:
                    continue
                
                # Check for tables
                tables = page.extract_tables()
                has_table_on_page = len(tables) > 0
                
                lines = text.split('\n')
                
                for line in lines:
                    line = line.strip()
                    
                    # Skip empty lines
                    if not line:
                        continue
                    
                    # Check if this is a structural heading
                    is_heading, heading_type, section_num = StructureDetector.is_heading(line)
                    
                    if is_heading:
                        # Save current section if it has content
                        if current_section['content_lines']:
                            chunk = self._create_chunk(current_section, len(chunks))
                            if chunk:
                                chunks.append(chunk)
                        
                        # Start new section
                        current_section = {
                            'content_lines': [line],  # Include heading in content
                            'title': line,
                            'type': heading_type,
                            'section_number': section_num,
                            'page_start': page_num + 1,
                            'page_end': page_num + 1,
                            'has_table': has_table_on_page
                        }
                    else:
                        # Add to current section
                        current_section['content_lines'].append(line)
                        current_section['page_end'] = page_num + 1
                        if has_table_on_page:
                            current_section['has_table'] = True
                
                # Progress report
                if (page_num + 1) % 20 == 0:
                    print(f"  Processed {page_num + 1}/{total_pages} pages, {len(chunks)} sections identified")
            
            # Don't forget last section
            if current_section['content_lines']:
                chunk = self._create_chunk(current_section, len(chunks))
                if chunk:
                    chunks.append(chunk)
        
        # Print summary
        print(f"\n✅ Structure-based chunking complete!")
        print(f"  Total pages: {total_pages}")
        print(f"  Total sections: {len(chunks)}")
        if chunks:
            avg_tokens = sum(c.metadata.token_count for c in chunks) / len(chunks)
            print(f"  Average tokens per section: {avg_tokens:.0f}")
            print(f"  Token range: {min(c.metadata.token_count for c in chunks)} - {max(c.metadata.token_count for c in chunks)}")
        
        return chunks
    
    def _create_chunk(self, section: Dict, chunk_index: int) -> Optional[Chunk]:
        """Create chunk from accumulated section with semantic enrichment"""
        
        # Join all lines with proper spacing
        raw_content = '\n'.join(section['content_lines'])
        
        # Skip if too short (likely page headers/footers)
        if len(raw_content) < 50:
            return None
        
        # CRITICAL: Enrich content with section context for better embedding
        # Format: "Section: <heading>\nTopic: <type>\n\n<content>"
        section_title = section['title'][:200] if section['title'] else "General Content"
        section_type_label = section['type'].replace('_', ' ').title()
        
        # Create semantically enriched content for embedding
        enriched_content = f"Section: {section_title}\nTopic: {section_type_label}\nYear: 2023\n\n{raw_content}"
        
        # Calculate metrics
        token_count = self._estimate_tokens(enriched_content)
        char_count = len(enriched_content)
        sentence_count = self._count_sentences(raw_content)
        
        # Extract metadata
        amounts = StructureDetector.extract_amounts(raw_content)
        keywords = StructureDetector.extract_keywords(raw_content)
        
        # Add section-specific keywords
        if 'standard_deduction' in section['type']:
            keywords.extend(['standard deduction', 'filing status', 'deduction amount'])
        elif 'filing_info' in section['type']:
            keywords.extend(['due date', 'when to file', 'filing deadline'])
        elif 'credit' in section['type']:
            keywords.extend(['tax credit', 'refundable credit'])
        
        keywords = list(set(keywords))  # Remove duplicates
        
        # Extract tax-specific info
        line_match = re.search(r'Line\s+(\d+[a-z]?)', section['title'], re.IGNORECASE)
        schedule_match = re.search(r'Schedule\s+([A-Z])', section['title'], re.IGNORECASE)
        year_match = re.search(r'202[0-9]', raw_content)
        
        # Determine rule type based on section
        rule_type = "general"
        if 'deduction' in section['type'] or 'deduction' in section['title'].lower():
            rule_type = "deduction_rule"
        elif 'credit' in section['type'] or 'credit' in section['title'].lower():
            rule_type = "credit_rule"
        elif 'filing' in section['type']:
            rule_type = "filing_requirement"
        elif 'line_instruction' in section['type']:
            rule_type = "line_instruction"
        
        # Build metadata with strong semantic labels
        metadata = ChunkMetadata(
            document_id=self.document_id,
            document_name=self.pdf_path.name,
            document_type=self.document_type,
            section_title=section_title,
            section_type=section['type'],
            section_number=section['section_number'],
            rule_type=rule_type,
            topic=section_title,
            page_number=section['page_start'],
            page_start=section['page_start'],
            page_end=section['page_end'],
            token_count=token_count,
            char_count=char_count,
            sentence_count=sentence_count,
            has_table=section['has_table'],
            has_amounts=len(amounts) > 0,
            line_number=line_match.group(1) if line_match else None,
            schedule_name=schedule_match.group(1) if schedule_match else None,
            tax_year=int(year_match.group()) if year_match else 2023,
            keywords=keywords,
            chunk_id=self._generate_chunk_id(chunk_index),
            chunk_index=chunk_index
        )
        
        # Store enriched content for embedding, but keep raw content accessible
        return Chunk(
            chunk_id=metadata.chunk_id,
            content=enriched_content,  # THIS is what gets embedded
            metadata=metadata
        )


if __name__ == "__main__":
    # Test the chunker
    chunker = StructureBasedChunker("../../data/raw/i1040gi.pdf")
    chunks = chunker.chunk_pdf(max_pages=20)
    
    print(f"\n📊 Sample chunks:")
    for i, chunk in enumerate(chunks[:3]):
        print(f"\n--- Chunk {i+1} ---")
        print(f"Title: {chunk.metadata.section_title}")
        print(f"Type: {chunk.metadata.section_type}")
        print(f"Pages: {chunk.metadata.page_start}-{chunk.metadata.page_end}")
        print(f"Tokens: {chunk.metadata.token_count}")
        print(f"Content preview: {chunk.content[:200]}...")
