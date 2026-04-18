"""Intelligent manuscript parser using Claude API."""

import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from anthropic import Anthropic


@dataclass
class ParsedSection:
    """Represents a parsed section of the manuscript."""
    title: str
    content: str
    level: int = 1  # 1 for section, 2 for subsection


@dataclass
class ParsedTable:
    """Represents a parsed table with data."""
    caption: str
    data: List[List[str]]
    label: str
    position: int  # Position in document


@dataclass
class ParsedFigure:
    """Represents a figure requirement."""
    caption: str
    description: str
    figure_type: str  # 'plot', 'architecture', 'image'
    data: Optional[Dict[str, Any]] = None
    label: str = ""
    position: int = 0


@dataclass
class ParsedReference:
    """Represents a citation in the text."""
    citation_text: str  # e.g., "Smith et al. 2024"
    context: str  # Surrounding text for context
    position: int


@dataclass
class ParsedManuscript:
    """Complete parsed manuscript structure."""
    title: str
    authors: List[str]
    abstract: str
    sections: List[ParsedSection]
    tables: List[ParsedTable]
    figures: List[ParsedFigure]
    references: List[ParsedReference]
    keywords: List[str] = field(default_factory=list)


class ManuscriptParser:
    """Parse free-form TXT manuscripts into structured format."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize parser with optional Claude API key."""
        self.client = Anthropic(api_key=api_key) if api_key else None

    def parse(self, txt_content: str) -> ParsedManuscript:
        """Parse manuscript text into structured format."""
        if self.client:
            return self._parse_with_ai(txt_content)
        else:
            return self._parse_with_rules(txt_content)

    def _parse_with_ai(self, txt_content: str) -> ParsedManuscript:
        """Use Claude API for intelligent parsing."""
        prompt = f"""Parse this academic manuscript and extract its structure in JSON format.

Manuscript:
{txt_content}

Extract:
1. Title, authors, abstract
2. All sections (identify section hierarchy)
3. Tables (extract data in structured format)
4. Figures (identify what needs to be generated, extract data if present)
5. References (identify citations in text like "Smith et al. 2024" or [1])

Return JSON with this structure:
{{
    "title": "...",
    "authors": ["...", "..."],
    "abstract": "...",
    "sections": [
        {{"title": "Introduction", "content": "...", "level": 1}},
        {{"title": "Background", "content": "...", "level": 2}}
    ],
    "tables": [
        {{
            "caption": "...",
            "label": "tab:results",
            "data": [["Header1", "Header2"], ["Row1Col1", "Row1Col2"]],
            "position": 100
        }}
    ],
    "figures": [
        {{
            "caption": "...",
            "description": "...",
            "figure_type": "plot|architecture|image",
            "label": "fig:arch",
            "data": {{}},
            "position": 50
        }}
    ],
    "references": [
        {{
            "citation_text": "Smith et al. 2024",
            "context": "...surrounding text...",
            "position": 200
        }}
    ]
}}

Be thorough and preserve all content."""

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=16000,
            messages=[{"role": "user", "content": prompt}]
        )

        # Extract JSON from response
        import json
        response_text = response.content[0].text

        # Find JSON in response (handle markdown code blocks)
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            parsed_data = json.loads(json_match.group(1))
        else:
            # Try to parse entire response as JSON
            parsed_data = json.loads(response_text)

        return self._convert_to_manuscript(parsed_data)

    def _parse_with_rules(self, txt_content: str) -> ParsedManuscript:
        """Fallback rule-based parsing."""
        lines = txt_content.split('\n')

        # Simple heuristics
        title = lines[0].strip() if lines else "Untitled"
        authors = []
        abstract = ""
        sections = []
        tables = []
        figures = []
        references = []

        current_section = None
        current_content = []
        in_abstract = False

        for i, line in enumerate(lines[1:], 1):
            line_stripped = line.strip()

            # Detect abstract
            if re.match(r'^abstract:?$', line_stripped, re.IGNORECASE):
                in_abstract = True
                continue

            # Detect section headers (all caps or numbered)
            if re.match(r'^(\d+\.?\s+)?[A-Z][A-Z\s]+$', line_stripped) or \
               re.match(r'^#+\s+', line_stripped):
                # Save previous section
                if current_section:
                    sections.append(ParsedSection(
                        title=current_section,
                        content='\n'.join(current_content).strip()
                    ))

                current_section = re.sub(r'^(\d+\.?\s+|#+\s+)', '', line_stripped).title()
                current_content = []
                in_abstract = False
                continue

            # Detect tables (simple markdown tables)
            if '|' in line and line.count('|') >= 2:
                table_data = self._extract_table(lines, i)
                if table_data:
                    tables.append(ParsedTable(
                        caption=f"Table {len(tables) + 1}",
                        data=table_data,
                        label=f"tab:table{len(tables) + 1}",
                        position=i
                    ))

            # Detect figure descriptions
            if re.match(r'^(figure|fig\.?)\s*\d*:', line_stripped, re.IGNORECASE):
                figures.append(ParsedFigure(
                    caption=line_stripped,
                    description=line_stripped,
                    figure_type='plot',
                    label=f"fig:figure{len(figures) + 1}",
                    position=i
                ))

            # Detect citations
            citations = re.findall(r'\[(\d+)\]|([A-Z][a-z]+\s+et\s+al\.?\s+\d{4})', line)
            for cite in citations:
                cite_text = cite[0] or cite[1]
                references.append(ParsedReference(
                    citation_text=cite_text,
                    context=line_stripped,
                    position=i
                ))

            # Accumulate content
            if in_abstract:
                abstract += line + '\n'
            elif current_section:
                current_content.append(line)

        # Save last section
        if current_section:
            sections.append(ParsedSection(
                title=current_section,
                content='\n'.join(current_content).strip()
            ))

        return ParsedManuscript(
            title=title,
            authors=authors,
            abstract=abstract.strip(),
            sections=sections,
            tables=tables,
            figures=figures,
            references=references
        )

    def _extract_table(self, lines: List[str], start_idx: int) -> Optional[List[List[str]]]:
        """Extract markdown table data."""
        table_lines = []
        for line in lines[start_idx:]:
            if '|' in line:
                # Parse table row
                cells = [cell.strip() for cell in line.split('|')[1:-1]]
                # Skip separator lines
                if not all(re.match(r'^:?-+:?$', cell) for cell in cells):
                    table_lines.append(cells)
            else:
                break

        return table_lines if len(table_lines) >= 2 else None

    def _convert_to_manuscript(self, data: Dict) -> ParsedManuscript:
        """Convert parsed JSON data to ParsedManuscript object."""
        return ParsedManuscript(
            title=data.get('title', 'Untitled'),
            authors=data.get('authors', []),
            abstract=data.get('abstract', ''),
            sections=[
                ParsedSection(**sec) for sec in data.get('sections', [])
            ],
            tables=[
                ParsedTable(**tbl) for tbl in data.get('tables', [])
            ],
            figures=[
                ParsedFigure(**fig) for fig in data.get('figures', [])
            ],
            references=[
                ParsedReference(**ref) for ref in data.get('references', [])
            ],
            keywords=data.get('keywords', [])
        )
