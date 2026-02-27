"""
Section-Aware PDF Chunker with Rich Metadata

This module implements intelligent chunking for tax documents:
- Detects document structure (sections, subsections, line numbers)
- Creates chunks preserving hierarchical context
- Generates rich metadata for each chunk
- Optimized for IRS forms and legal tax documents
"""

import PyPDF2
import pdfplumber
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import hashlib

@dataclass
class ChunkMetadata:
    """Metadata structure for each chunk"""
    # Document identification
    document_id: str
    document_name: str
    document_type: str
    document_path: str
    
    # Section information
    section_id: str
    section_title: str
    section_type: str  # line_instruction, section, table, schedule, legal_section
    section_number: Optional[str] = None
    subsection: Optional[str] = None
    
    # Hierarchy
    parent_section: Optional[str] = None
    section_path: str = ""  # e.g., "Income > Line 1 > Wages"
    section_level: int = 0
    
    # Location
    page_number: int = 0
    page_start: int = 0
    page_end: int = 0
    
    # Content properties
    token_count: int = 0
    char_count: int = 0
    has_table: bool = False
    has_list: bool = False
    
    # Tax-specific
    form_number: Optional[str] = None
    line_number: Optional[str] = None
    schedule_name: Optional[str] = None
    tax_year: Optional[int] = None
    
    # Relationships
    related_forms: List[str] = None
    references: List[str] = None
    keywords: List[str] = None
    
    # Processing metadata
    chunk_id: str = ""
    chunk_index: int = 0
    created_at: str = ""
    
    def __post_init__(self):
        if self.related_forms is None:
            self.related_forms = []
        if self.references is None:
            self.references = []
        if self.keywords is None:
            self.keywords = []
        if not self.created_at:
            self.created_at = datetime.now().isoformat()

@dataclass
class Chunk:
    """Represents a document chunk with content and metadata"""
    chunk_id: str
    content: str
    metadata: ChunkMetadata
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        return {
            'chunk_id': self.chunk_id,
            'content': self.content,
            'metadata': asdict(self.metadata)
        }


class SectionDetector:
    """Detects sections in PDF documents"""
    
    # Patterns for different document types
    PATTERNS = {
        'irs_line': r'Line\s+(\d+[a-z]?)',
        'irs_part': r'Part\s+([IVX]+)',
        'irs_schedule': r'Schedule\s+([A-Z0-9]+)',
        'us_code_section': r'§\s*(\d+)',
        'subsection_letter': r'^\(([a-z])\)',
        'subsection_number': r'^\((\d+)\)',
        'numbered_list': r'^\s*(\d+)\.\s',
        'bullet_point': r'^\s*[•·○●]\s',
        'heading': r'^([A-Z][A-Za-z\s]+)\.$',  # Capitalized heading with period
    }
    
    @staticmethod
    def detect_section_type(text: str) -> Optional[str]:
        """Detect what type of section this is"""
        text = text.strip()
        
        # Check IRS patterns
        if re.search(SectionDetector.PATTERNS['irs_line'], text, re.IGNORECASE):
            return 'line_instruction'
        if re.search(SectionDetector.PATTERNS['irs_part'], text, re.IGNORECASE):
            return 'part'
        if re.search(SectionDetector.PATTERNS['irs_schedule'], text, re.IGNORECASE):
            return 'schedule'
        
        # Check legal patterns
        if re.search(SectionDetector.PATTERNS['us_code_section'], text):
            return 'legal_section'
        if re.search(SectionDetector.PATTERNS['subsection_letter'], text):
            return 'subsection'
        
        # Check list patterns
        if re.search(SectionDetector.PATTERNS['numbered_list'], text):
            return 'numbered_list'
        if re.search(SectionDetector.PATTERNS['bullet_point'], text):
            return 'bullet_point'
        
        # Check for general heading
        if re.search(SectionDetector.PATTERNS['heading'], text):
            return 'heading'
        
        return 'content'
    
    @staticmethod
    def extract_section_number(text: str, section_type: str) -> Optional[str]:
        """Extract section/line number from text"""
        patterns = {
            'line_instruction': SectionDetector.PATTERNS['irs_line'],
            'part': SectionDetector.PATTERNS['irs_part'],
            'schedule': SectionDetector.PATTERNS['irs_schedule'],
            'legal_section': SectionDetector.PATTERNS['us_code_section'],
            'subsection': SectionDetector.PATTERNS['subsection_letter'],
            'numbered_list': SectionDetector.PATTERNS['numbered_list'],
        }
        
        if section_type in patterns:
            match = re.search(patterns[section_type], text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None


class MetadataExtractor:
    """Extracts metadata from document content"""
    
    # Tax-related form patterns
    FORM_PATTERNS = {
        'w2': r'\bW-?2\b',
        '1099': r'\b1099(-[A-Z]+)?\b',
        'schedule': r'\bSchedule\s+[A-Z0-9]+\b',
        'form': r'\bForm\s+\d+[A-Z]?\b',
        'publication': r'\bPub(?:lication)?\s+\d+\b',
    }
    
    # Common tax keywords
    TAX_KEYWORDS = [
        'income', 'deduction', 'credit', 'tax', 'filing', 'return',
        'exemption', 'withholding', 'refund', 'payment', 'liability',
        'adjusted gross income', 'standard deduction', 'itemized',
        'capital gains', 'dividends', 'interest', 'wages', 'salary'
    ]
    
    @staticmethod
    def extract_form_references(text: str) -> List[str]:
        """Extract referenced forms from text"""
        forms = set()
        for form_type, pattern in MetadataExtractor.FORM_PATTERNS.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            forms.update(matches)
        return sorted(list(forms))
    
    @staticmethod
    def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
        """Extract relevant tax keywords from text"""
        text_lower = text.lower()
        found_keywords = []
        
        for keyword in MetadataExtractor.TAX_KEYWORDS:
            if keyword in text_lower:
                found_keywords.append(keyword)
                if len(found_keywords) >= max_keywords:
                    break
        
        return found_keywords
    
    @staticmethod
    def extract_tax_year(text: str) -> Optional[int]:
        """Extract tax year from text"""
        # Look for patterns like "2023", "Tax Year 2023"
        match = re.search(r'(?:tax\s+year\s+)?(\d{4})', text, re.IGNORECASE)
        if match:
            year = int(match.group(1))
            # Validate it's a reasonable tax year
            if 2000 <= year <= 2030:
                return year
        return None


class SectionAwareChunker:
    """Main chunker class with section-aware logic"""
    
    def __init__(
        self,
        pdf_path: str,
        chunk_size: int = 800,
        max_chunk_size: int = 1500,
        min_chunk_size: int = 200,
        overlap: int = 100
    ):
        self.pdf_path = Path(pdf_path)
        self.chunk_size = chunk_size
        self.max_chunk_size = max_chunk_size
        self.min_chunk_size = min_chunk_size
        self.overlap = overlap
        
        self.document_type = self._detect_document_type()
        self.document_id = self._generate_document_id()
        
    def _detect_document_type(self) -> str:
        """Detect document type from filename"""
        filename = self.pdf_path.name.lower()
        
        if '1040' in filename or 'i1040' in filename:
            return 'IRS_Form_Instructions'
        elif 'usc' in filename or 'code' in filename:
            return 'US_Code'
        elif 'schedule' in filename:
            return 'IRS_Schedule'
        else:
            return 'Tax_Document'
    
    def _generate_document_id(self) -> str:
        """Generate unique document ID"""
        return hashlib.md5(str(self.pdf_path).encode()).hexdigest()[:12]
    
    def _generate_chunk_id(self, page_num: int, section_num: int) -> str:
        """Generate unique chunk ID"""
        base = f"{self.document_id}_p{page_num}_s{section_num}"
        return hashlib.md5(base.encode()).hexdigest()[:16]
    
    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count (rough approximation)"""
        # Approximate: 1 token ≈ 4 characters
        return len(text) // 4
    
    def chunk_pdf(self, max_pages: Optional[int] = None) -> List[Chunk]:
        """Main method to chunk the PDF"""
        print(f"\n{'='*80}")
        print(f"🔪 CHUNKING: {self.pdf_path.name}")
        print(f"{'='*80}")
        print(f"Document Type: {self.document_type}")
        print(f"Target Chunk Size: {self.chunk_size} tokens")
        print(f"Overlap: {self.overlap} tokens\n")
        
        chunks = []
        chunk_index = 0
        
        with pdfplumber.open(self.pdf_path) as pdf:
            total_pages = len(pdf.pages) if max_pages is None else min(max_pages, len(pdf.pages))
            
            for page_num in range(total_pages):
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if not text:
                    continue
                
                # Detect tables on page
                has_table = len(page.extract_tables()) > 0
                
                # Split into sections
                page_chunks = self._chunk_page(
                    text, 
                    page_num + 1, 
                    has_table,
                    chunk_index
                )
                
                chunks.extend(page_chunks)
                chunk_index += len(page_chunks)
                
                if (page_num + 1) % 10 == 0:
                    print(f"  Processed {page_num + 1}/{total_pages} pages, {len(chunks)} chunks created")
        
        print(f"\n✅ Chunking complete!")
        print(f"  Total pages processed: {total_pages}")
        print(f"  Total chunks created: {len(chunks)}")
        print(f"  Average tokens per chunk: {sum(c.metadata.token_count for c in chunks) / len(chunks):.0f}")
        
        return chunks
    
    def _chunk_page(
        self, 
        text: str, 
        page_num: int, 
        has_table: bool,
        start_index: int
    ) -> List[Chunk]:
        """Chunk a single page into sections"""
        chunks = []
        
        # Split into lines
        lines = text.split('\n')
        
        current_section = {
            'lines': [],
            'section_type': 'content',
            'section_title': '',
            'section_number': None,
            'start_line': 0
        }
        
        for line_num, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Detect if this is a section header
            section_type = SectionDetector.detect_section_type(line)
            
            # If we found a new section header and we have content, create a chunk
            if section_type in ['line_instruction', 'part', 'schedule', 'legal_section', 'heading']:
                if current_section['lines']:
                    # Create chunk from accumulated content
                    chunk = self._create_chunk_from_section(
                        current_section,
                        page_num,
                        has_table,
                        start_index + len(chunks)
                    )
                    if chunk:
                        chunks.append(chunk)
                
                # Start new section
                current_section = {
                    'lines': [line],
                    'section_type': section_type,
                    'section_title': line,
                    'section_number': SectionDetector.extract_section_number(line, section_type),
                    'start_line': line_num
                }
            else:
                # Add to current section
                current_section['lines'].append(line)
        
        # Don't forget the last section
        if current_section['lines']:
            chunk = self._create_chunk_from_section(
                current_section,
                page_num,
                has_table,
                start_index + len(chunks)
            )
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def _create_chunk_from_section(
        self,
        section: Dict,
        page_num: int,
        has_table: bool,
        chunk_index: int
    ) -> Optional[Chunk]:
        """Create a chunk from section data"""
        content = '\n'.join(section['lines'])
        
        # Check if content is large enough
        token_count = self._estimate_tokens(content)
        if token_count < self.min_chunk_size:
            return None
        
        # If too large, split it (simplified - in production, split more intelligently)
        if token_count > self.max_chunk_size:
            # For now, truncate (TODO: implement smart splitting)
            max_chars = self.max_chunk_size * 4
            content = content[:max_chars]
            token_count = self.max_chunk_size
        
        # Extract metadata
        chunk_id = self._generate_chunk_id(page_num, chunk_index)
        
        # Detect form references and keywords
        form_refs = MetadataExtractor.extract_form_references(content)
        keywords = MetadataExtractor.extract_keywords(content)
        tax_year = MetadataExtractor.extract_tax_year(content)
        
        # Build section path
        section_path = section['section_title'][:50] if section['section_title'] else "Content"
        
        # Create metadata
        metadata = ChunkMetadata(
            document_id=self.document_id,
            document_name=self.pdf_path.name,
            document_type=self.document_type,
            document_path=str(self.pdf_path),
            section_id=f"s_{chunk_index}",
            section_title=section['section_title'],
            section_type=section['section_type'],
            section_number=section['section_number'],
            section_path=section_path,
            page_number=page_num,
            page_start=page_num,
            page_end=page_num,
            token_count=token_count,
            char_count=len(content),
            has_table=has_table,
            line_number=section['section_number'] if section['section_type'] == 'line_instruction' else None,
            tax_year=tax_year,
            related_forms=form_refs,
            keywords=keywords,
            chunk_id=chunk_id,
            chunk_index=chunk_index
        )
        
        return Chunk(chunk_id=chunk_id, content=content, metadata=metadata)


def main():
    """Test the chunker"""
    import json
    
    # Chunk IRS Form 1040 instructions
    pdf_path = "backend/data/raw/i1040gi.pdf"
    
    if Path(pdf_path).exists():
        chunker = SectionAwareChunker(
            pdf_path=pdf_path,
            chunk_size=800,
            max_chunk_size=1500,
            min_chunk_size=200,
            overlap=100
        )
        
        # Process first 20 pages as test
        chunks = chunker.chunk_pdf(max_pages=20)
        
        # Display sample chunks
        print(f"\n{'='*80}")
        print("📄 SAMPLE CHUNKS")
        print(f"{'='*80}\n")
        
        for i, chunk in enumerate(chunks[:5], 1):
            print(f"Chunk {i}:")
            print(f"  ID: {chunk.chunk_id}")
            print(f"  Type: {chunk.metadata.section_type}")
            print(f"  Title: {chunk.metadata.section_title[:60]}...")
            print(f"  Page: {chunk.metadata.page_number}")
            print(f"  Tokens: {chunk.metadata.token_count}")
            print(f"  Keywords: {', '.join(chunk.metadata.keywords[:5])}")
            print(f"  Content preview: {chunk.content[:150]}...")
            print()
        
        # Save sample chunk to JSON
        sample_path = Path("backend/data/processed/sample_chunks.json")
        sample_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(sample_path, 'w') as f:
            sample_data = [chunks[i].to_dict() for i in range(min(10, len(chunks)))]
            json.dump(sample_data, f, indent=2)
        
        print(f"✅ Sample chunks saved to: {sample_path}")
    
    else:
        print(f"❌ PDF not found: {pdf_path}")


if __name__ == "__main__":
    main()
