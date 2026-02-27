"""
PDF Text Cleaner for IRS Documents

This module cleans raw PDF text extraction before chunking:
1. Removes hyphenated line breaks (sit-\nuation → situation)
2. Reconstructs full sentences across line breaks
3. Strips repeated headers/footers
4. Normalizes whitespace
5. Preserves tables and structured content

Critical for IRS documents where broken words destroy semantic meaning.
"""

import re
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class CleanedPage:
    """Represents a cleaned page of text"""
    page_number: int
    raw_text: str
    cleaned_text: str
    removed_headers: List[str]
    removed_footers: List[str]


class PDFTextCleaner:
    """
    Cleans raw PDF text extraction to make it semantically coherent.
    """
    
    # Common IRS document headers/footers to remove
    COMMON_HEADERS_FOOTERS = [
        r'Department of the Treasury.*Internal Revenue Service',
        r'www\.irs\.gov',
        r'Page \d+ of \d+',
        r'\d{2}:\d{2} - \d{2}-[A-Z][a-z]{2}-\d{4}',
        r'Fileid:.*?source',
        r'MUST be removed before printing',
        r'The type and rule above prints on all proofs',
        r'including departmental reproduction proofs',
        r'Cat\. No\. \d+[A-Z]*',
        r'Form \d+[A-Z]* \(\d{4}\)',
        r'Userid: [A-Z]+\s+Schema:',
        r'Leadpct: \d+%\s+Pt\. size:',
        r'Draft\s+Ok to Print',
        r'Init\. & Date\)',
    ]
    
    def __init__(self, aggressive_cleaning: bool = True):
        """
        Initialize the cleaner.
        
        Args:
            aggressive_cleaning: If True, removes more potential noise
        """
        self.aggressive_cleaning = aggressive_cleaning
    
    def clean_page(self, text: str, page_number: int) -> CleanedPage:
        """
        Clean a single page of text.
        
        Args:
            text: Raw text from PDF extraction
            page_number: Page number for tracking
            
        Returns:
            CleanedPage object with cleaned text and metadata
        """
        raw_text = text
        removed_headers = []
        removed_footers = []
        
        # Step 1: Remove headers and footers
        for pattern in self.COMMON_HEADERS_FOOTERS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                removed_headers.extend(matches)
                text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        # Step 2: Fix hyphenated line breaks (sit-\nuation → situation)
        # Must preserve intentional hyphens like "tax-exempt"
        text = self._fix_hyphenated_breaks(text)
        
        # Step 3: Reconstruct sentences across line breaks
        text = self._reconstruct_sentences(text)
        
        # Step 4: Normalize whitespace
        text = self._normalize_whitespace(text)
        
        # Step 5: Clean up artifacts
        text = self._remove_artifacts(text)
        
        return CleanedPage(
            page_number=page_number,
            raw_text=raw_text,
            cleaned_text=text,
            removed_headers=removed_headers,
            removed_footers=removed_footers
        )
    
    def _fix_hyphenated_breaks(self, text: str) -> str:
        """
        Fix words broken across lines with hyphens.
        
        Examples:
            sit-\nuation → situation
            standard de-\nduction → standard deduction
            
        But preserve:
            tax-exempt (intentional hyphen)
            self-employment (compound word)
        """
        # Pattern: word fragment, hyphen, newline, word fragment
        # Only join if both fragments start with lowercase (middle of word)
        def join_hyphenated(match):
            before = match.group(1)
            after = match.group(2)
            
            # If next char after newline is lowercase, it's likely a broken word
            if after and after[0].islower():
                return before + after
            else:
                # Keep the hyphen (compound word like "tax-exempt")
                return before + '-' + after
        
        text = re.sub(r'(\w+)-\s*\n\s*(\w+)', join_hyphenated, text)
        return text
    
    def _reconstruct_sentences(self, text: str) -> str:
        """
        Reconstruct sentences broken across lines.
        
        Rules:
        - If line ends mid-sentence (no period), join with next line
        - Preserve paragraph breaks (double newline)
        - Preserve list items and structured content
        """
        lines = text.split('\n')
        reconstructed = []
        current_sentence = []
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # Skip empty lines (preserve paragraph breaks)
            if not line:
                if current_sentence:
                    reconstructed.append(' '.join(current_sentence))
                    current_sentence = []
                reconstructed.append('')  # Preserve blank line
                continue
            
            # Check if line is a heading (short, title case, or all caps)
            if self._is_likely_heading(line):
                if current_sentence:
                    reconstructed.append(' '.join(current_sentence))
                    current_sentence = []
                reconstructed.append(line)
                continue
            
            # Check if line is a list item or bullet point
            if re.match(r'^[•\-\*]\s+', line) or re.match(r'^\d+\.\s+', line):
                if current_sentence:
                    reconstructed.append(' '.join(current_sentence))
                    current_sentence = []
                reconstructed.append(line)
                continue
            
            # Add to current sentence
            current_sentence.append(line)
            
            # If line ends with sentence-ending punctuation, complete sentence
            if re.search(r'[.!?]$', line) or re.search(r'[.!?]["\']$', line):
                reconstructed.append(' '.join(current_sentence))
                current_sentence = []
        
        # Don't forget last sentence
        if current_sentence:
            reconstructed.append(' '.join(current_sentence))
        
        return '\n'.join(reconstructed)
    
    def _is_likely_heading(self, line: str) -> bool:
        """
        Detect if a line is likely a heading.
        
        Headings are typically:
        - Short (< 100 chars)
        - All caps OR Title Case
        - No sentence-ending punctuation OR ends with period
        """
        if len(line) > 100:
            return False
        
        # All caps (but not single words)
        if line.isupper() and len(line.split()) >= 2:
            return True
        
        # Title case with period ending
        if line[0].isupper() and line.endswith('.') and len(line.split()) >= 3:
            return True
        
        # Starts with "Line", "Part", "Schedule" (IRS-specific)
        if re.match(r'^(Line|Part|Schedule|Section)\s+', line, re.IGNORECASE):
            return True
        
        return False
    
    def _normalize_whitespace(self, text: str) -> str:
        """
        Normalize whitespace:
        - Replace multiple spaces with single space
        - Replace tabs with spaces
        - Preserve single newlines and paragraph breaks
        """
        lines = text.split('\n')
        normalized_lines = []
        
        for line in lines:
            # Replace tabs with spaces
            line = line.replace('\t', ' ')
            # Replace multiple spaces with single space
            line = re.sub(r' {2,}', ' ', line)
            # Strip leading/trailing whitespace
            line = line.strip()
            normalized_lines.append(line)
        
        # Join and normalize paragraph breaks
        text = '\n'.join(normalized_lines)
        # Replace 3+ newlines with 2 (paragraph break)
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        return text
    
    def _remove_artifacts(self, text: str) -> str:
        """
        Remove PDF extraction artifacts:
        - Unicode characters that shouldn't be there
        - Repeated special characters
        - Broken formatting marks
        """
        # Remove control characters except newline and tab
        text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
        
        # Fix common Unicode issues
        text = text.replace('\u2013', '-')  # En dash
        text = text.replace('\u2014', '—')  # Em dash
        text = text.replace('\u2019', "'")  # Right single quote
        text = text.replace('\u201c', '"')  # Left double quote
        text = text.replace('\u201d', '"')  # Right double quote
        
        # Remove repeated dots (more than 3)
        text = re.sub(r'\.{4,}', '...', text)
        
        # Remove repeated underscores (table artifacts)
        text = re.sub(r'_{5,}', '', text)
        
        return text
    
    def clean_document(self, pages_text: List[Tuple[int, str]]) -> List[CleanedPage]:
        """
        Clean all pages in a document.
        
        Args:
            pages_text: List of (page_number, raw_text) tuples
            
        Returns:
            List of CleanedPage objects
        """
        cleaned_pages = []
        
        for page_num, raw_text in pages_text:
            cleaned = self.clean_page(raw_text, page_num)
            cleaned_pages.append(cleaned)
        
        return cleaned_pages
    
    def extract_table_of_contents(self, text: str) -> List[Tuple[str, int]]:
        """
        Extract table of contents to identify real section headings.
        
        Returns:
            List of (section_title, page_number) tuples
        """
        toc_entries = []
        
        # Pattern: Title followed by dots and page number
        # Example: "What's New . . . . . . . . . . . . 5"
        pattern = r'^(.+?)\s*\.{2,}\s*(\d+)$'
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            match = re.match(pattern, line)
            if match:
                title = match.group(1).strip()
                page_num = int(match.group(2))
                toc_entries.append((title, page_num))
        
        return toc_entries


if __name__ == "__main__":
    # Test the cleaner
    test_text = """Department of the Treasury Internal Revenue Service www.irs.gov
Page 33 of 114 13:55 - 27-Dec-2023
Fileid: … ions/i1040/2023/a/xml/cycle08/source (Init. & Date) _______
MUST be removed before printing.

Standard Deduction Amount In-
creased.

For 2023, the standard de-
duction amount has been increased for all
filers. The amounts are:
• Single or married filing separately—
$13,850
• Married filing jointly or qualify-
ing surviving spouse—$27,700
• Head of household—$20,800

ADDITIONAL STANDARD DEDUC-
TION

If you were born before January 2,
1959, or were blind at the end of 2023,
your standard deduction is higher."""
    
    cleaner = PDFTextCleaner()
    cleaned = cleaner.clean_page(test_text, 33)
    
    print("ORIGINAL:")
    print(test_text[:300])
    print("\n" + "="*80 + "\n")
    print("CLEANED:")
    print(cleaned.cleaned_text[:300])
    print(f"\n\nRemoved {len(cleaned.removed_headers)} headers/footers")
