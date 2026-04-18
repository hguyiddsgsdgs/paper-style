"""Automatic reference finder using Semantic Scholar API."""

import re
import requests
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from time import sleep


@dataclass
class Citation:
    """Represents a citation with BibTeX entry."""
    key: str
    bibtex: str
    title: str
    authors: List[str]
    year: int
    venue: str


class ReferenceFinder:
    """Find and generate BibTeX entries for citations."""

    def __init__(self):
        """Initialize reference finder with Semantic Scholar API."""
        self.api_base = "https://api.semanticscholar.org/graph/v1"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'PaperStyleMCP/0.1.0'
        })

    def find_citation(self, citation_text: str, context: str = "") -> Optional[Citation]:
        """Find BibTeX entry for a citation.

        Args:
            citation_text: Citation text (e.g., "Smith et al. 2024")
            context: Surrounding context to help identify paper

        Returns:
            Citation object with BibTeX entry, or None if not found
        """
        # Extract author and year
        author_year = self._parse_citation(citation_text)
        if not author_year:
            return None

        author, year = author_year

        # Search Semantic Scholar
        paper = self._search_semantic_scholar(author, year, context)
        if not paper:
            return None

        # Generate BibTeX
        bibtex = self._generate_bibtex(paper)
        key = self._generate_key(paper)

        return Citation(
            key=key,
            bibtex=bibtex,
            title=paper.get('title', ''),
            authors=[a['name'] for a in paper.get('authors', [])],
            year=paper.get('year', year),
            venue=paper.get('venue', '')
        )

    def _parse_citation(self, citation_text: str) -> Optional[Tuple[str, int]]:
        """Parse citation text to extract author and year.

        Args:
            citation_text: Citation text

        Returns:
            Tuple of (author_name, year) or None
        """
        # Pattern: "Author et al. 2024" or "Author and Author 2024"
        pattern = r'([A-Z][a-z]+)(?:\s+et\s+al\.?|\s+and\s+[A-Z][a-z]+)?\s+(\d{4})'
        match = re.search(pattern, citation_text)

        if match:
            author = match.group(1)
            year = int(match.group(2))
            return author, year

        # Pattern: [1], [2], etc. - cannot extract author/year
        return None

    def _search_semantic_scholar(
        self,
        author: str,
        year: int,
        context: str = ""
    ) -> Optional[Dict]:
        """Search Semantic Scholar API for paper.

        Args:
            author: First author name
            year: Publication year
            context: Context to help identify paper

        Returns:
            Paper metadata dict or None
        """
        # Extract potential title keywords from context
        keywords = self._extract_keywords(context)

        # Build query
        query = f"{author} {year}"
        if keywords:
            query += f" {' '.join(keywords[:3])}"

        try:
            # Search papers
            url = f"{self.api_base}/paper/search"
            params = {
                'query': query,
                'limit': 5,
                'fields': 'title,authors,year,venue,citationCount,abstract'
            }

            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            papers = data.get('data', [])

            if not papers:
                return None

            # Filter by year
            papers = [p for p in papers if p.get('year') == year]

            if not papers:
                return papers[0] if data.get('data') else None

            # Return most cited paper
            papers.sort(key=lambda p: p.get('citationCount', 0), reverse=True)
            return papers[0]

        except Exception as e:
            print(f"Error searching Semantic Scholar: {e}")
            return None

    def _extract_keywords(self, context: str) -> List[str]:
        """Extract potential title keywords from context.

        Args:
            context: Surrounding text

        Returns:
            List of keywords
        """
        # Remove common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at',
                     'to', 'for', 'of', 'with', 'by', 'from', 'as', 'is', 'was'}

        words = re.findall(r'\b[A-Z][a-z]+\b', context)
        keywords = [w for w in words if w.lower() not in stop_words]

        return keywords[:5]

    def _generate_bibtex(self, paper: Dict) -> str:
        """Generate BibTeX entry from paper metadata.

        Args:
            paper: Paper metadata from Semantic Scholar

        Returns:
            BibTeX entry string
        """
        key = self._generate_key(paper)
        title = paper.get('title', 'Unknown Title')
        authors = paper.get('authors', [])
        year = paper.get('year', 'Unknown')
        venue = paper.get('venue', '')

        # Format authors
        author_str = ' and '.join([a['name'] for a in authors])

        # Determine entry type
        entry_type = 'inproceedings' if venue else 'article'

        bibtex = f"@{entry_type}{{{key},\n"
        bibtex += f"  title={{{title}}},\n"
        bibtex += f"  author={{{author_str}}},\n"
        bibtex += f"  year={{{year}}},\n"

        if venue:
            bibtex += f"  booktitle={{{venue}}},\n"

        bibtex += "}\n"

        return bibtex

    def _generate_key(self, paper: Dict) -> str:
        """Generate BibTeX key from paper metadata.

        Args:
            paper: Paper metadata

        Returns:
            BibTeX key (e.g., "smith2024neural")
        """
        authors = paper.get('authors', [])
        year = paper.get('year', 'unknown')
        title = paper.get('title', '')

        # First author last name
        if authors:
            first_author = authors[0]['name'].split()[-1].lower()
        else:
            first_author = 'unknown'

        # First significant word from title
        title_words = re.findall(r'\b[A-Za-z]{4,}\b', title)
        title_word = title_words[0].lower() if title_words else 'paper'

        return f"{first_author}{year}{title_word}"

    def batch_find_citations(
        self,
        citations: List[Tuple[str, str]]
    ) -> Dict[str, Citation]:
        """Find multiple citations in batch.

        Args:
            citations: List of (citation_text, context) tuples

        Returns:
            Dictionary mapping citation_text to Citation objects
        """
        results = {}

        for i, (cite_text, context) in enumerate(citations):
            citation = self.find_citation(cite_text, context)
            if citation:
                results[cite_text] = citation

            # Rate limiting
            if i < len(citations) - 1:
                sleep(0.5)

        return results

    def generate_bibliography(self, citations: List[Citation]) -> str:
        """Generate complete bibliography file content.

        Args:
            citations: List of Citation objects

        Returns:
            Complete .bib file content
        """
        bib_content = "% Auto-generated bibliography\n\n"

        for citation in citations:
            bib_content += citation.bibtex + "\n"

        return bib_content
