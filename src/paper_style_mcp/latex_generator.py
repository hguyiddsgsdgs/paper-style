"""Generate LaTeX source code from parsed manuscript."""

from pathlib import Path
from typing import List, Dict, Optional
from .parser import ParsedManuscript, ParsedSection, ParsedTable, ParsedFigure


class LaTeXGenerator:
    """Generate CVPR-format LaTeX from parsed manuscript."""

    def __init__(self, template_dir: Path, output_dir: Path):
        """Initialize LaTeX generator.

        Args:
            template_dir: Directory containing LaTeX template files
            output_dir: Directory to write generated LaTeX files
        """
        self.template_dir = Path(template_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        manuscript: ParsedManuscript,
        citation_keys: Dict[str, str]
    ) -> Path:
        """Generate complete LaTeX project from manuscript.

        Args:
            manuscript: Parsed manuscript structure
            citation_keys: Mapping from citation text to BibTeX keys

        Returns:
            Path to main .tex file
        """
        # Generate individual section files
        self._generate_abstract(manuscript.abstract)
        self._generate_sections(manuscript.sections, citation_keys)

        # Generate main file
        main_file = self._generate_main(manuscript)

        # Generate constants file
        self._generate_constants(manuscript)

        return main_file

    def _generate_abstract(self, abstract: str) -> None:
        """Generate abstract.tex file."""
        content = "\\begin{abstract}\n"
        content += abstract + "\n"
        content += "\\end{abstract}\n"

        output_path = self.output_dir / "00_abstract.tex"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def _generate_sections(
        self,
        sections: List[ParsedSection],
        citation_keys: Dict[str, str]
    ) -> None:
        """Generate section .tex files."""
        section_mapping = {
            'introduction': '01_intro.tex',
            'related work': '02_related.tex',
            'method': '03_method.tex',
            'methodology': '03_method.tex',
            'approach': '03_method.tex',
            'experiments': '04_experiments.tex',
            'results': '04_experiments.tex',
            'evaluation': '04_experiments.tex',
            'conclusion': '10_conclusion.tex',
        }

        for i, section in enumerate(sections):
            # Determine filename
            section_lower = section.title.lower()
            filename = section_mapping.get(section_lower, f"{i+1:02d}_{section_lower.replace(' ', '_')}.tex")

            # Generate content
            content = self._format_section(section, citation_keys)

            # Write file
            output_path = self.output_dir / filename
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)

    def _format_section(
        self,
        section: ParsedSection,
        citation_keys: Dict[str, str]
    ) -> str:
        """Format a section with proper LaTeX commands.

        Args:
            section: Parsed section
            citation_keys: Citation text to BibTeX key mapping

        Returns:
            Formatted LaTeX content
        """
        level_cmd = "\\section" if section.level == 1 else "\\subsection"
        content = f"{level_cmd}{{{section.title}}}\n"
        content += f"\\label{{sec:{section.title.lower().replace(' ', '_')}}}\n\n"

        # Process content: replace citations
        text = section.content
        for cite_text, bib_key in citation_keys.items():
            # Replace [1], [2], etc.
            text = text.replace(f"[{cite_text}]", f"\\cite{{{bib_key}}}")
            # Replace "Author et al. 2024"
            text = text.replace(cite_text, f"\\cite{{{bib_key}}}")

        content += text + "\n"

        return content

    def _generate_main(self, manuscript: ParsedManuscript) -> Path:
        """Generate main .tex file.

        Args:
            manuscript: Parsed manuscript

        Returns:
            Path to main .tex file
        """
        content = r"""\input{_constants}
\cameraready % camera-ready mode (no line numbers)

\pdfoutput=1
\documentclass[10pt,twocolumn,letterpaper]{article}
\input{cvpr_header}

\begin{document}
%% TITLE
\title{\paperTitle}
\author{\authorBlock}
\maketitle

\input{00_abstract}
"""

        # Add section inputs (detect which files exist)
        section_files = [
            '01_intro.tex',
            '02_related.tex',
            '03_method.tex',
            '04_experiments.tex',
            '10_conclusion.tex'
        ]

        for section_file in section_files:
            if (self.output_dir / section_file).exists():
                content += f"\\input{{{section_file.replace('.tex', '')}}}\n"

        # Add bibliography
        content += r"""
{\small
\bibliographystyle{ieeenat_fullname}
\bibliography{11_references}
}

\end{document}
"""

        output_path = self.output_dir / "_main.tex"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return output_path

    def _generate_constants(self, manuscript: ParsedManuscript) -> None:
        """Generate _constants.tex file with paper metadata.

        Args:
            manuscript: Parsed manuscript
        """
        # Format authors
        if manuscript.authors:
            author_block = " \\and ".join(manuscript.authors)
        else:
            author_block = "Anonymous Authors"

        content = f"""% Paper metadata
\\newcommand{{\\confName}}{{CVPR}}
\\newcommand{{\\confYear}}{{2026}}
\\newcommand{{\\paperTitle}}{{{manuscript.title}}}
\\newcommand{{\\authorBlock}}{{{author_block}}}
"""

        output_path = self.output_dir / "_constants.tex"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def generate_table_tex(self, table: ParsedTable, output_path: Path) -> None:
        """Generate LaTeX table code.

        Args:
            table: Parsed table data
            output_path: Output file path
        """
        if not table.data or len(table.data) < 2:
            return

        headers = table.data[0]
        rows = table.data[1:]

        # Determine column alignment
        col_spec = 'l' + 'c' * (len(headers) - 1)

        content = "\\begin{table}[t]\n"
        content += "\\centering\n"
        content += f"\\caption{{{table.caption}}}\n"
        content += f"\\label{{{table.label}}}\n"
        content += f"\\begin{{tabular}}{{{col_spec}}}\n"
        content += "\\hline\n"

        # Headers
        content += " & ".join(headers) + " \\\\\n"
        content += "\\hline\n"

        # Rows
        for row in rows:
            content += " & ".join(str(cell) for cell in row) + " \\\\\n"

        content += "\\hline\n"
        content += "\\end{tabular}\n"
        content += "\\end{table}\n"

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def generate_figure_tex(
        self,
        figure: ParsedFigure,
        figure_path: Path,
        output_path: Path
    ) -> None:
        """Generate LaTeX figure inclusion code.

        Args:
            figure: Parsed figure metadata
            figure_path: Path to generated figure file
            output_path: Output .tex file path
        """
        # Get relative path from output directory
        rel_path = figure_path.relative_to(self.output_dir.parent)

        content = "\\begin{figure}[t]\n"
        content += "\\centering\n"
        content += f"\\includegraphics[width=\\columnwidth]{{{rel_path.as_posix()}}}\n"
        content += f"\\caption{{{figure.caption}}}\n"
        content += f"\\label{{{figure.label}}}\n"
        content += "\\end{figure}\n"

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def copy_template_files(self) -> None:
        """Copy necessary template files to output directory."""
        import shutil

        template_files = [
            'cvpr.sty',
            'cvpr_header.tex',
            'ieeenat_fullname.bst',
            '_macros.tex'
        ]

        for filename in template_files:
            src = self.template_dir / filename
            dst = self.output_dir / filename

            if src.exists():
                shutil.copy2(src, dst)
