"""
PDF Structure Analyzer

This script analyzes PDF documents to understand their structure before chunking.
It detects:
- Headings and sections
- Font sizes and styles
- Page layout
- Tables and figures
- Cross-references
"""

import PyPDF2
import pdfplumber
from pathlib import Path
import re
from collections import Counter, defaultdict

class PDFAnalyzer:
    """Analyze PDF structure for intelligent chunking"""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = Path(pdf_path)
        self.filename = self.pdf_path.name
        
    def analyze_structure(self, max_pages: int = 10):
        """Comprehensive PDF structure analysis"""
        print("=" * 80)
        print(f"📄 ANALYZING: {self.filename}")
        print("=" * 80)
        
        # Basic info
        self._analyze_basic_info()
        
        # Text extraction and analysis
        self._analyze_text_structure(max_pages)
        
        # Font and style analysis
        self._analyze_fonts_and_styles(max_pages)
        
        # Section detection
        self._detect_sections(max_pages)
        
        # Content patterns
        self._analyze_content_patterns(max_pages)
        
    def _analyze_basic_info(self):
        """Get basic PDF information"""
        print("\n📊 BASIC INFORMATION")
        print("-" * 80)
        
        with open(self.pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            print(f"File: {self.filename}")
            print(f"Size: {self.pdf_path.stat().st_size / 1024 / 1024:.2f} MB")
            print(f"Pages: {len(pdf_reader.pages)}")
            
            # Metadata
            if pdf_reader.metadata:
                print(f"\nMetadata:")
                for key, value in pdf_reader.metadata.items():
                    if value:
                        print(f"  {key}: {value}")
    
    def _analyze_text_structure(self, max_pages):
        """Analyze text structure"""
        print("\n📝 TEXT STRUCTURE (First {} pages)".format(max_pages))
        print("-" * 80)
        
        with pdfplumber.open(self.pdf_path) as pdf:
            total_chars = 0
            total_words = 0
            total_lines = 0
            
            for i, page in enumerate(pdf.pages[:max_pages]):
                text = page.extract_text()
                if text:
                    total_chars += len(text)
                    total_words += len(text.split())
                    total_lines += len(text.split('\n'))
            
            print(f"Total characters: {total_chars:,}")
            print(f"Total words: {total_words:,}")
            print(f"Total lines: {total_lines:,}")
            print(f"Avg words per page: {total_words / min(max_pages, len(pdf.pages)):.0f}")
            print(f"Avg chars per word: {total_chars / total_words if total_words > 0 else 0:.1f}")
    
    def _analyze_fonts_and_styles(self, max_pages):
        """Analyze fonts and text styles to identify headings"""
        print("\n🔤 FONT ANALYSIS")
        print("-" * 80)
        
        font_sizes = Counter()
        font_names = Counter()
        
        with pdfplumber.open(self.pdf_path) as pdf:
            for page in pdf.pages[:max_pages]:
                # Extract characters with font info
                chars = page.chars
                for char in chars:
                    if 'size' in char:
                        font_sizes[round(char['size'], 1)] += 1
                    if 'fontname' in char:
                        font_names[char['fontname']] += 1
        
        print("Most common font sizes (likely indicating structure):")
        for size, count in font_sizes.most_common(10):
            print(f"  Size {size}: {count:,} characters")
        
        print("\nMost common fonts:")
        for font, count in font_names.most_common(5):
            print(f"  {font}: {count:,} characters")
    
    def _detect_sections(self, max_pages):
        """Detect section patterns in the document"""
        print("\n📑 SECTION DETECTION")
        print("-" * 80)
        
        # Common patterns
        patterns = {
            'IRS Line Numbers': r'Line\s+\d+[a-z]?',
            'IRS Parts': r'Part\s+[IVX]+',
            'IRS Schedules': r'Schedule\s+[A-Z]',
            'US Code Sections': r'§\s*\d+',
            'Subsections (letters)': r'^\([a-z]\)',
            'Subsections (numbers)': r'^\(\d+\)',
            'Numbered Sections': r'^(Chapter|Section|Article)\s+\d+',
            'Bullet Points': r'^\s*[•·○●]\s',
            'Numbered Lists': r'^\s*\d+\.\s',
        }
        
        matches = defaultdict(list)
        
        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages[:max_pages], 1):
                text = page.extract_text()
                if not text:
                    continue
                
                lines = text.split('\n')
                for line_num, line in enumerate(lines, 1):
                    for pattern_name, pattern in patterns.items():
                        if re.search(pattern, line, re.IGNORECASE):
                            matches[pattern_name].append({
                                'page': page_num,
                                'line': line_num,
                                'text': line.strip()[:80]  # First 80 chars
                            })
        
        print("Detected section patterns:")
        for pattern_name, found in matches.items():
            if found:
                print(f"\n  ✓ {pattern_name}: {len(found)} occurrences")
                # Show first 3 examples
                for match in found[:3]:
                    print(f"    Page {match['page']}: {match['text']}")
    
    def _analyze_content_patterns(self, max_pages):
        """Analyze content patterns and keywords"""
        print("\n🔍 CONTENT ANALYSIS")
        print("-" * 80)
        
        # Tax-related keywords
        tax_keywords = [
            'income', 'deduction', 'credit', 'tax', 'filing',
            'return', 'form', 'schedule', 'exemption', 'withholding',
            'taxpayer', 'liability', 'refund', 'payment', 'gross',
            'adjusted', 'standard', 'itemized'
        ]
        
        keyword_counts = Counter()
        
        with pdfplumber.open(self.pdf_path) as pdf:
            for page in pdf.pages[:max_pages]:
                text = page.extract_text()
                if text:
                    text_lower = text.lower()
                    for keyword in tax_keywords:
                        keyword_counts[keyword] += text_lower.count(keyword)
        
        print("Top tax-related keywords:")
        for keyword, count in keyword_counts.most_common(15):
            if count > 0:
                print(f"  '{keyword}': {count} occurrences")
        
        # Detect tables
        print("\n📊 Table Detection:")
        with pdfplumber.open(self.pdf_path) as pdf:
            tables_found = 0
            for page_num, page in enumerate(pdf.pages[:max_pages], 1):
                tables = page.extract_tables()
                if tables:
                    tables_found += len(tables)
                    print(f"  Page {page_num}: {len(tables)} table(s)")
            
            if tables_found == 0:
                print("  No tables detected in first {} pages".format(max_pages))
    
    def get_sample_pages(self, pages=[0, 1, 2]):
        """Extract sample pages for manual inspection"""
        print("\n📄 SAMPLE PAGE CONTENT")
        print("=" * 80)
        
        with pdfplumber.open(self.pdf_path) as pdf:
            for page_num in pages:
                if page_num < len(pdf.pages):
                    print(f"\n--- PAGE {page_num + 1} ---")
                    text = pdf.pages[page_num].extract_text()
                    if text:
                        # Show first 1000 characters
                        print(text[:1000])
                        if len(text) > 1000:
                            print("\n... (truncated)")
                    print("-" * 80)


def main():
    """Analyze all PDFs"""
    
    # PDF files to analyze
    pdfs = [
        "backend/data/raw/i1040gi.pdf",
        "backend/data/raw/usc26@118-78.pdf",
        "backend/data/raw/BE Assigenment Email.pdf"
    ]
    
    for pdf_path in pdfs:
        if Path(pdf_path).exists():
            analyzer = PDFAnalyzer(pdf_path)
            
            # Full analysis
            analyzer.analyze_structure(max_pages=10)
            
            # Sample pages
            if "i1040gi" in pdf_path or "usc26" in pdf_path:
                analyzer.get_sample_pages(pages=[0, 1, 5])
            
            print("\n" + "=" * 80)
            print("")
        else:
            print(f"❌ File not found: {pdf_path}\n")


if __name__ == "__main__":
    main()
