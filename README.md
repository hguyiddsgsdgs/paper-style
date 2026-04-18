# Paper Style MCP

Convert manuscript text files into publication-ready academic papers with automatic figure generation, citation management, and LaTeX compilation.

## Features

- 🤖 **AI-Powered Parsing**: Intelligently extracts structure from free-form text manuscripts
- 📊 **Automatic Figure Generation**: Creates publication-quality plots, charts, and visualizations
- 🏗️ **Architecture Diagrams**: Generates model architecture diagrams from text descriptions
- 📚 **Smart Citation Finding**: Automatically finds and generates BibTeX entries using Semantic Scholar
- 📄 **LaTeX Generation**: Produces clean, conference-ready LaTeX source
- 🎨 **Academic Styling**: Nature/Science-inspired color schemes and typography
- ✅ **One-Click Compilation**: Generates final PDF with proper formatting

## Installation

```bash
# Clone or navigate to the project
cd paper-style

# Install with uv (recommended)
uv pip install -e .

# Or with pip
pip install -e .
```

## Quick Start

### 1. Prepare Your Manuscript

Create a TXT file with your paper content. The parser is flexible and works with free-form text:

```text
Deep Learning for Image Classification

John Smith, Jane Doe, Bob Johnson

Abstract:
We propose a novel deep learning approach for image classification...

Introduction
Recent advances in computer vision have shown...

Method
Our approach consists of three main components...

Table: Results on ImageNet
| Method | Accuracy | Speed |
| Ours | 95.2% | 10ms |
| ResNet | 92.1% | 15ms |

Figure: Model architecture with 3 convolutional layers, 2 fully connected layers

Experiments
We evaluate on ImageNet dataset. Smith et al. 2024 showed similar results...

References:
Smith et al. 2024 - "Deep Learning Advances"
```

### 2. Generate Your Paper

```python
from paper_style_mcp.server import generate_paper

# Generate complete paper
result = await generate_paper({
    "manuscript_path": "my_paper.txt",
    "template": "cvpr",
    "output_name": "my_paper_output",
    "anthropic_api_key": "your-api-key"  # Optional, for AI parsing
})
```

### 3. Use as MCP Server

Add to your Claude Desktop config (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "paper-style": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\download\\agent\\MCP\\paper-style",
        "run",
        "python",
        "-m",
        "paper_style_mcp.server"
      ],
      "env": {
        "ANTHROPIC_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

Then in Claude Desktop:

```
Use the paper-style MCP to convert my manuscript.txt into a CVPR paper
```

## MCP Tools

### `generate_paper`
Main tool that orchestrates the entire pipeline:
- Parses manuscript
- Generates figures and tables
- Finds citations
- Compiles to PDF

**Arguments:**
- `manuscript_path`: Path to TXT manuscript
- `template`: Paper template (default: "cvpr")
- `output_name`: Output directory name
- `anthropic_api_key`: Optional API key for AI parsing

### `parse_manuscript`
Parse manuscript into structured JSON format.

### `generate_figures`
Generate academic-style figures from data.

### `generate_architecture_diagram`
Create model architecture diagrams from text descriptions.

### `find_citations`
Automatically find BibTeX entries for citations.

### `compile_latex`
Compile LaTeX source to PDF.

## Manuscript Format

The parser is flexible and handles various formats:

### Sections
```
Introduction
RELATED WORK
# Method
## Subsection
```

### Tables
```
| Method | Accuracy | Speed |
| Ours | 95.2 | 10ms |
| Baseline | 92.1 | 15ms |
```

### Figures
```
Figure: Line plot showing accuracy over epochs
Data: epochs=[1,2,3,4,5], accuracy=[0.7,0.8,0.85,0.9,0.92]

Figure: Model architecture with 3 CNN layers (64, 128, 256 channels)
```

### Citations
```
Smith et al. 2024 showed that...
Previous work [1] demonstrated...
```

## Templates

Currently supported:
- **CVPR 2026** (default)

More templates coming soon (NeurIPS, ICML, ICLR, ACL, etc.)

## Output Structure

```
output/
└── my_paper/
    ├── _main.tex          # Main LaTeX file
    ├── _main.pdf          # Generated PDF
    ├── _constants.tex     # Paper metadata
    ├── 00_abstract.tex    # Abstract
    ├── 01_intro.tex       # Introduction
    ├── 02_related.tex     # Related work
    ├── 03_method.tex      # Method
    ├── 04_experiments.tex # Experiments
    ├── 10_conclusion.tex  # Conclusion
    ├── 11_references.bib  # Bibliography
    ├── figs/              # Generated figures
    │   ├── fig_results.pdf
    │   └── fig_architecture.tex
    └── tables/            # Generated tables
        └── tab_results.tex
```

## Configuration

### Figure Styles
Choose from academic color palettes:
- `nature`: Nature journal style (default)
- `science`: Science journal style
- `default`: Matplotlib default

### LaTeX Compilation
Requires local LaTeX installation:
- **Windows**: MiKTeX (already detected on your system ✅)
- **macOS**: MacTeX
- **Linux**: TeX Live

## Example Workflow

```python
from pathlib import Path
from paper_style_mcp.parser import ManuscriptParser
from paper_style_mcp.latex_generator import LaTeXGenerator
from paper_style_mcp.figure_generator import FigureGenerator
from paper_style_mcp.compiler import LaTeXCompiler

# 1. Parse manuscript
parser = ManuscriptParser(api_key="your-key")
manuscript = parser.parse(Path("paper.txt").read_text())

# 2. Generate figures
fig_gen = FigureGenerator(Path("output/figs"), style="nature")
for figure in manuscript.figures:
    if figure.data:
        fig_gen.generate_figure(
            figure.figure_type,
            figure.data,
            figure.label,
            figure.caption
        )

# 3. Generate LaTeX
latex_gen = LaTeXGenerator(
    Path("templates/cvpr"),
    Path("output")
)
latex_gen.generate(manuscript, citation_keys={})

# 4. Compile to PDF
compiler = LaTeXCompiler(Path("output"))
pdf_path = compiler.compile()
print(f"PDF generated: {pdf_path}")
```

## Requirements

- Python 3.10+
- LaTeX distribution (MiKTeX/TeX Live)
- Anthropic API key (optional, for AI parsing)

## Development

```bash
# Install dev dependencies
uv pip install -e ".[dev]"

# Run tests
pytest

# Format code
black src/
ruff check src/
```

## Troubleshooting

### "pdflatex not found"
Install MiKTeX (Windows) or TeX Live (Linux/macOS).

### "Compilation failed"
Check the log file in the output directory for detailed errors.

### "Citation not found"
The Semantic Scholar API may not have the paper. Add it manually to `11_references.bib`.

### "Figure looks wrong"
Adjust the data format or use a different figure type. See examples in the documentation.

## Contributing

Contributions welcome! Please:
1. Add tests for new features
2. Follow PEP 8 style
3. Update documentation

## License

MIT License

## Acknowledgments

- CVPR LaTeX template by [apoorvkh](https://github.com/apoorvkh/cvpr-latex-template)
- Semantic Scholar API for citation data
- Anthropic Claude for intelligent parsing
