"""MCP server for paper style conversion."""

import os
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.server import Server
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource
from pydantic import BaseModel, Field

from .parser import ManuscriptParser, ParsedManuscript
from .latex_generator import LaTeXGenerator
from .figure_generator import FigureGenerator
from .architecture_generator import ArchitectureGenerator
from .reference_finder import ReferenceFinder
from .compiler import LaTeXCompiler


# Initialize MCP server
app = Server("paper-style-mcp")

# Global paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"
OUTPUT_BASE = PROJECT_ROOT / "output"


class GeneratePaperArgs(BaseModel):
    """Arguments for generate_paper tool."""
    manuscript_path: str = Field(description="Path to TXT manuscript file")
    template: str = Field(default="cvpr", description="Paper template (cvpr, neurips, etc.)")
    output_name: str = Field(default="paper", description="Output directory name")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key for AI parsing")


class ParseManuscriptArgs(BaseModel):
    """Arguments for parse_manuscript tool."""
    manuscript_path: str = Field(description="Path to TXT manuscript file")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key for AI parsing")


class GenerateFiguresArgs(BaseModel):
    """Arguments for generate_figures tool."""
    manuscript_json: str = Field(description="JSON string of parsed manuscript")
    output_dir: str = Field(description="Output directory for figures")
    style: str = Field(default="nature", description="Figure style (nature, science, default)")


class FindCitationsArgs(BaseModel):
    """Arguments for find_citations tool."""
    manuscript_json: str = Field(description="JSON string of parsed manuscript")


class CompileLatexArgs(BaseModel):
    """Arguments for compile_latex tool."""
    latex_dir: str = Field(description="Directory containing LaTeX files")


@app.list_tools()
async def list_tools() -> List[Tool]:
    """List available MCP tools."""
    return [
        Tool(
            name="generate_paper",
            description="Generate complete publication-ready paper from TXT manuscript. "
                       "This is the main tool that orchestrates parsing, figure generation, "
                       "citation finding, and LaTeX compilation.",
            inputSchema=GeneratePaperArgs.model_json_schema()
        ),
        Tool(
            name="parse_manuscript",
            description="Parse TXT manuscript into structured format. "
                       "Extracts title, authors, sections, tables, figures, and references.",
            inputSchema=ParseManuscriptArgs.model_json_schema()
        ),
        Tool(
            name="generate_figures",
            description="Generate academic-style figures from parsed manuscript data. "
                       "Creates high-quality plots, charts, and visualizations.",
            inputSchema=GenerateFiguresArgs.model_json_schema()
        ),
        Tool(
            name="generate_architecture_diagram",
            description="Generate model architecture diagram from text description.",
            inputSchema={
                "type": "object",
                "properties": {
                    "description": {
                        "type": "string",
                        "description": "Text description of model architecture"
                    },
                    "output_dir": {
                        "type": "string",
                        "description": "Output directory"
                    },
                    "label": {
                        "type": "string",
                        "description": "Figure label (e.g., fig:architecture)"
                    }
                },
                "required": ["description", "output_dir", "label"]
            }
        ),
        Tool(
            name="find_citations",
            description="Automatically find and generate BibTeX entries for citations in manuscript.",
            inputSchema=FindCitationsArgs.model_json_schema()
        ),
        Tool(
            name="compile_latex",
            description="Compile LaTeX source to PDF using pdflatex.",
            inputSchema=CompileLatexArgs.model_json_schema()
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> List[TextContent]:
    """Handle tool calls."""

    if name == "generate_paper":
        return await generate_paper(arguments)
    elif name == "parse_manuscript":
        return await parse_manuscript(arguments)
    elif name == "generate_figures":
        return await generate_figures(arguments)
    elif name == "generate_architecture_diagram":
        return await generate_architecture_diagram(arguments)
    elif name == "find_citations":
        return await find_citations(arguments)
    elif name == "compile_latex":
        return await compile_latex(arguments)
    else:
        raise ValueError(f"Unknown tool: {name}")


async def generate_paper(args: Dict[str, Any]) -> List[TextContent]:
    """Generate complete paper from manuscript."""
    manuscript_path = Path(args["manuscript_path"])
    template = args.get("template", "cvpr")
    output_name = args.get("output_name", "paper")
    api_key = args.get("anthropic_api_key") or os.getenv("ANTHROPIC_API_KEY")

    if not manuscript_path.exists():
        return [TextContent(type="text", text=f"Error: Manuscript file not found: {manuscript_path}")]

    # Create output directory
    output_dir = OUTPUT_BASE / output_name
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Step 1: Parse manuscript
        parser = ManuscriptParser(api_key=api_key)
        manuscript_text = manuscript_path.read_text(encoding='utf-8')
        manuscript = parser.parse(manuscript_text)

        # Step 2: Find citations
        ref_finder = ReferenceFinder()
        citation_map = {}

        if manuscript.references:
            citations_to_find = [(ref.citation_text, ref.context) for ref in manuscript.references]
            found_citations = ref_finder.batch_find_citations(citations_to_find)

            for cite_text, citation in found_citations.items():
                citation_map[cite_text] = citation.key

            # Generate bibliography
            bib_content = ref_finder.generate_bibliography(list(found_citations.values()))
            (output_dir / "11_references.bib").write_text(bib_content, encoding='utf-8')

        # Step 3: Generate figures
        fig_dir = output_dir / "figs"
        fig_generator = FigureGenerator(fig_dir, style="nature")

        for figure in manuscript.figures:
            if figure.figure_type == "architecture":
                arch_gen = ArchitectureGenerator(fig_dir)
                arch_gen.generate_from_description(
                    figure.description,
                    figure.label,
                    figure.caption
                )
            elif figure.data:
                fig_generator.generate_figure(
                    figure.figure_type,
                    figure.data,
                    figure.label,
                    figure.caption
                )

        # Step 4: Generate LaTeX
        template_dir = TEMPLATES_DIR / template
        latex_gen = LaTeXGenerator(template_dir, output_dir)
        latex_gen.copy_template_files()
        main_file = latex_gen.generate(manuscript, citation_map)

        # Generate tables
        table_dir = output_dir / "tables"
        table_dir.mkdir(exist_ok=True)
        for table in manuscript.tables:
            table_path = table_dir / f"{table.label.replace(':', '_')}.tex"
            latex_gen.generate_table_tex(table, table_path)

        # Step 5: Compile to PDF
        compiler = LaTeXCompiler(output_dir)
        pdf_path = compiler.compile()

        result = f"""✅ Paper generated successfully!

📄 Output: {pdf_path}
📁 LaTeX source: {output_dir}

📊 Statistics:
- Sections: {len(manuscript.sections)}
- Figures: {len(manuscript.figures)}
- Tables: {len(manuscript.tables)}
- References: {len(citation_map)}

You can now open the PDF or edit the LaTeX source files."""

        return [TextContent(type="text", text=result)]

    except Exception as e:
        return [TextContent(type="text", text=f"❌ Error generating paper: {str(e)}")]


async def parse_manuscript(args: Dict[str, Any]) -> List[TextContent]:
    """Parse manuscript and return structured JSON."""
    manuscript_path = Path(args["manuscript_path"])
    api_key = args.get("anthropic_api_key") or os.getenv("ANTHROPIC_API_KEY")

    if not manuscript_path.exists():
        return [TextContent(type="text", text=f"Error: File not found: {manuscript_path}")]

    try:
        parser = ManuscriptParser(api_key=api_key)
        manuscript_text = manuscript_path.read_text(encoding='utf-8')
        manuscript = parser.parse(manuscript_text)

        # Convert to JSON
        result = {
            "title": manuscript.title,
            "authors": manuscript.authors,
            "abstract": manuscript.abstract,
            "sections": [
                {"title": s.title, "content": s.content, "level": s.level}
                for s in manuscript.sections
            ],
            "tables": [
                {"caption": t.caption, "label": t.label, "data": t.data}
                for t in manuscript.tables
            ],
            "figures": [
                {"caption": f.caption, "description": f.description,
                 "type": f.figure_type, "label": f.label}
                for f in manuscript.figures
            ],
            "references": [
                {"text": r.citation_text, "context": r.context}
                for r in manuscript.references
            ]
        }

        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    except Exception as e:
        return [TextContent(type="text", text=f"Error parsing manuscript: {str(e)}")]


async def generate_figures(args: Dict[str, Any]) -> List[TextContent]:
    """Generate figures from manuscript data."""
    try:
        manuscript_data = json.loads(args["manuscript_json"])
        output_dir = Path(args["output_dir"])
        style = args.get("style", "nature")

        output_dir.mkdir(parents=True, exist_ok=True)

        fig_generator = FigureGenerator(output_dir, style=style)
        generated_files = []

        for fig in manuscript_data.get("figures", []):
            if fig.get("data"):
                fig_path = fig_generator.generate_figure(
                    fig["type"],
                    fig["data"],
                    fig["label"],
                    fig.get("caption", "")
                )
                generated_files.append(str(fig_path))

        result = f"✅ Generated {len(generated_files)} figures:\n"
        result += "\n".join(f"- {f}" for f in generated_files)

        return [TextContent(type="text", text=result)]

    except Exception as e:
        return [TextContent(type="text", text=f"Error generating figures: {str(e)}")]


async def generate_architecture_diagram(args: Dict[str, Any]) -> List[TextContent]:
    """Generate architecture diagram."""
    try:
        description = args["description"]
        output_dir = Path(args["output_dir"])
        label = args["label"]

        output_dir.mkdir(parents=True, exist_ok=True)

        arch_gen = ArchitectureGenerator(output_dir)
        tex_path = arch_gen.generate_from_description(description, label)

        return [TextContent(type="text", text=f"✅ Architecture diagram generated: {tex_path}")]

    except Exception as e:
        return [TextContent(type="text", text=f"Error generating architecture: {str(e)}")]


async def find_citations(args: Dict[str, Any]) -> List[TextContent]:
    """Find citations and generate BibTeX."""
    try:
        manuscript_data = json.loads(args["manuscript_json"])

        ref_finder = ReferenceFinder()
        citations_to_find = [
            (ref["text"], ref.get("context", ""))
            for ref in manuscript_data.get("references", [])
        ]

        found_citations = ref_finder.batch_find_citations(citations_to_find)

        result = f"✅ Found {len(found_citations)} citations:\n\n"
        for cite_text, citation in found_citations.items():
            result += f"[{citation.key}] {citation.title}\n"
            result += f"  Authors: {', '.join(citation.authors[:3])}\n"
            result += f"  Year: {citation.year}\n\n"

        # Generate bibliography
        bib_content = ref_finder.generate_bibliography(list(found_citations.values()))
        result += f"\n📚 BibTeX entries:\n{bib_content}"

        return [TextContent(type="text", text=result)]

    except Exception as e:
        return [TextContent(type="text", text=f"Error finding citations: {str(e)}")]


async def compile_latex(args: Dict[str, Any]) -> List[TextContent]:
    """Compile LaTeX to PDF."""
    try:
        latex_dir = Path(args["latex_dir"])

        if not latex_dir.exists():
            return [TextContent(type="text", text=f"Error: Directory not found: {latex_dir}")]

        compiler = LaTeXCompiler(latex_dir)
        pdf_path = compiler.compile()

        return [TextContent(type="text", text=f"✅ PDF compiled successfully: {pdf_path}")]

    except Exception as e:
        return [TextContent(type="text", text=f"❌ Compilation failed: {str(e)}")]


def main():
    """Run the MCP server."""
    import asyncio
    from mcp.server.stdio import stdio_server

    async def run():
        async with stdio_server() as (read_stream, write_stream):
            await app.run(read_stream, write_stream, app.create_initialization_options())

    asyncio.run(run())


if __name__ == "__main__":
    main()
