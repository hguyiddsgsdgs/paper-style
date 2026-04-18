"""HTTP server for paper style conversion - AutoDL compatible."""

import os
import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

from .parser import ManuscriptParser
from .latex_generator import LaTeXGenerator
from .figure_generator import FigureGenerator
from .architecture_generator import ArchitectureGenerator
from .reference_finder import ReferenceFinder
from .compiler import LaTeXCompiler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Paper Style MCP HTTP Server",
    description="Convert manuscripts to publication-ready papers via HTTP API",
    version="0.1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"
OUTPUT_BASE = PROJECT_ROOT / "output"
UPLOAD_DIR = PROJECT_ROOT / "temp" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# Request models
class GeneratePaperRequest(BaseModel):
    manuscript_path: str = Field(description="Path to TXT manuscript file")
    template: str = Field(default="cvpr", description="Paper template")
    output_name: str = Field(default="paper", description="Output directory name")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")


class ParseManuscriptRequest(BaseModel):
    manuscript_path: str = Field(description="Path to TXT manuscript file")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")


class GenerateFiguresRequest(BaseModel):
    manuscript_json: str = Field(description="JSON string of parsed manuscript")
    output_dir: str = Field(description="Output directory for figures")
    style: str = Field(default="nature", description="Figure style")


class FindCitationsRequest(BaseModel):
    manuscript_json: str = Field(description="JSON string of parsed manuscript")


class CompileLatexRequest(BaseModel):
    latex_dir: str = Field(description="Directory containing LaTeX files")


@app.get("/")
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Paper Style MCP HTTP Server",
        "version": "0.1.0",
        "status": "running",
        "endpoints": {
            "config": "/config",
            "health": "/health",
            "tools": "/tools",
            "generate_paper": "/generate_paper",
            "parse_manuscript": "/parse_manuscript",
            "generate_figures": "/generate_figures",
            "find_citations": "/find_citations",
            "compile_latex": "/compile_latex",
            "upload": "/upload"
        }
    }


@app.get("/config")
async def get_config():
    """Return client configuration in JSON format."""
    server_url = os.getenv("SERVER_URL", "http://localhost:6006")

    return {
        "server": {
            "url": server_url,
            "protocol": "http",
            "version": "0.1.0"
        },
        "endpoints": {
            "generate_paper": f"{server_url}/generate_paper",
            "parse_manuscript": f"{server_url}/parse_manuscript",
            "generate_figures": f"{server_url}/generate_figures",
            "find_citations": f"{server_url}/find_citations",
            "compile_latex": f"{server_url}/compile_latex",
            "upload": f"{server_url}/upload"
        },
        "usage": {
            "description": "Paper Style MCP - Convert manuscripts to publication-ready papers",
            "example": {
                "method": "POST",
                "url": f"{server_url}/generate_paper",
                "body": {
                    "manuscript_path": "/path/to/manuscript.txt",
                    "template": "cvpr",
                    "output_name": "my_paper",
                    "anthropic_api_key": "your-api-key"
                }
            }
        },
        "templates": ["cvpr"],
        "figure_styles": ["nature", "science", "default"]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "paper-style-mcp"}


@app.get("/tools")
async def list_tools():
    """List available tools."""
    return {
        "tools": [
            {
                "name": "generate_paper",
                "description": "Generate complete publication-ready paper from TXT manuscript",
                "method": "POST",
                "endpoint": "/generate_paper"
            },
            {
                "name": "parse_manuscript",
                "description": "Parse TXT manuscript into structured format",
                "method": "POST",
                "endpoint": "/parse_manuscript"
            },
            {
                "name": "generate_figures",
                "description": "Generate academic-style figures from parsed manuscript data",
                "method": "POST",
                "endpoint": "/generate_figures"
            },
            {
                "name": "find_citations",
                "description": "Automatically find and generate BibTeX entries",
                "method": "POST",
                "endpoint": "/find_citations"
            },
            {
                "name": "compile_latex",
                "description": "Compile LaTeX source to PDF",
                "method": "POST",
                "endpoint": "/compile_latex"
            }
        ]
    }


@app.post("/upload")
async def upload_manuscript(file: UploadFile = File(...)):
    """Upload manuscript file."""
    try:
        file_path = UPLOAD_DIR / file.filename
        content = await file.read()
        file_path.write_bytes(content)

        return {
            "status": "success",
            "filename": file.filename,
            "path": str(file_path),
            "size": len(content)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.post("/generate_paper")
async def generate_paper(request: GeneratePaperRequest):
    """Generate complete paper from manuscript."""
    manuscript_path = Path(request.manuscript_path)
    api_key = request.anthropic_api_key or os.getenv("ANTHROPIC_API_KEY")

    if not manuscript_path.exists():
        raise HTTPException(status_code=404, detail=f"Manuscript file not found: {manuscript_path}")

    output_dir = OUTPUT_BASE / request.output_name
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Parse manuscript
        parser = ManuscriptParser(api_key=api_key)
        manuscript_text = manuscript_path.read_text(encoding='utf-8')
        manuscript = parser.parse(manuscript_text)

        # Find citations
        ref_finder = ReferenceFinder()
        citation_map = {}

        if manuscript.references:
            citations_to_find = [(ref.citation_text, ref.context) for ref in manuscript.references]
            found_citations = ref_finder.batch_find_citations(citations_to_find)

            for cite_text, citation in found_citations.items():
                citation_map[cite_text] = citation.key

            bib_content = ref_finder.generate_bibliography(list(found_citations.values()))
            (output_dir / "11_references.bib").write_text(bib_content, encoding='utf-8')

        # Generate figures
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

        # Generate LaTeX
        template_dir = TEMPLATES_DIR / request.template
        latex_gen = LaTeXGenerator(template_dir, output_dir)
        latex_gen.copy_template_files()
        main_file = latex_gen.generate(manuscript, citation_map)

        # Generate tables
        table_dir = output_dir / "tables"
        table_dir.mkdir(exist_ok=True)
        for table in manuscript.tables:
            table_path = table_dir / f"{table.label.replace(':', '_')}.tex"
            latex_gen.generate_table_tex(table, table_path)

        # Compile to PDF
        compiler = LaTeXCompiler(output_dir)
        pdf_path = compiler.compile()

        return {
            "status": "success",
            "pdf_path": str(pdf_path),
            "output_dir": str(output_dir),
            "statistics": {
                "sections": len(manuscript.sections),
                "figures": len(manuscript.figures),
                "tables": len(manuscript.tables),
                "references": len(citation_map)
            }
        }

    except Exception as e:
        logger.error(f"Error generating paper: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating paper: {str(e)}")


@app.post("/parse_manuscript")
async def parse_manuscript(request: ParseManuscriptRequest):
    """Parse manuscript and return structured JSON."""
    manuscript_path = Path(request.manuscript_path)
    api_key = request.anthropic_api_key or os.getenv("ANTHROPIC_API_KEY")

    if not manuscript_path.exists():
        raise HTTPException(status_code=404, detail=f"File not found: {manuscript_path}")

    try:
        parser = ManuscriptParser(api_key=api_key)
        manuscript_text = manuscript_path.read_text(encoding='utf-8')
        manuscript = parser.parse(manuscript_text)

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

        return {"status": "success", "manuscript": result}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing manuscript: {str(e)}")


@app.post("/generate_figures")
async def generate_figures(request: GenerateFiguresRequest):
    """Generate figures from manuscript data."""
    try:
        manuscript_data = json.loads(request.manuscript_json)
        output_dir = Path(request.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        fig_generator = FigureGenerator(output_dir, style=request.style)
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

        return {
            "status": "success",
            "generated_files": generated_files,
            "count": len(generated_files)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating figures: {str(e)}")


@app.post("/find_citations")
async def find_citations(request: FindCitationsRequest):
    """Find citations and generate BibTeX."""
    try:
        manuscript_data = json.loads(request.manuscript_json)

        ref_finder = ReferenceFinder()
        citations_to_find = [
            (ref["text"], ref.get("context", ""))
            for ref in manuscript_data.get("references", [])
        ]

        found_citations = ref_finder.batch_find_citations(citations_to_find)

        citations_list = []
        for cite_text, citation in found_citations.items():
            citations_list.append({
                "key": citation.key,
                "title": citation.title,
                "authors": citation.authors[:3],
                "year": citation.year
            })

        bib_content = ref_finder.generate_bibliography(list(found_citations.values()))

        return {
            "status": "success",
            "citations": citations_list,
            "count": len(found_citations),
            "bibtex": bib_content
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error finding citations: {str(e)}")


@app.post("/compile_latex")
async def compile_latex(request: CompileLatexRequest):
    """Compile LaTeX to PDF."""
    latex_dir = Path(request.latex_dir)

    if not latex_dir.exists():
        raise HTTPException(status_code=404, detail=f"Directory not found: {latex_dir}")

    try:
        compiler = LaTeXCompiler(latex_dir)
        pdf_path = compiler.compile()

        return {
            "status": "success",
            "pdf_path": str(pdf_path)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Compilation failed: {str(e)}")


def start_server(host: str = "0.0.0.0", port: int = 6006):
    """Start the HTTP server."""
    logger.info(f"Starting Paper Style MCP HTTP Server on {host}:{port}")
    logger.info(f"Access configuration at http://{host}:{port}/config")
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    port = int(os.getenv("PORT", 6006))
    start_server(port=port)
