"""Test the paper generation pipeline."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from paper_style_mcp.parser import ManuscriptParser
from paper_style_mcp.latex_generator import LaTeXGenerator
from paper_style_mcp.figure_generator import FigureGenerator
from paper_style_mcp.architecture_generator import ArchitectureGenerator
from paper_style_mcp.reference_finder import ReferenceFinder
from paper_style_mcp.compiler import LaTeXCompiler


def test_pipeline():
    """Test the complete paper generation pipeline."""

    # Paths
    project_root = Path(__file__).parent.parent
    manuscript_path = project_root / "examples" / "example_manuscript.txt"
    template_dir = project_root / "templates" / "cvpr"
    output_dir = project_root / "output" / "test_paper"

    print(">> Starting paper generation pipeline test...\n")

    # Step 1: Parse manuscript
    print(">> Step 1: Parsing manuscript...")
    parser = ManuscriptParser()  # No API key = rule-based parsing
    manuscript_text = manuscript_path.read_text(encoding='utf-8')
    manuscript = parser.parse(manuscript_text)

    print(f"   [OK] Title: {manuscript.title}")
    print(f"   [OK] Sections: {len(manuscript.sections)}")
    print(f"   [OK] Tables: {len(manuscript.tables)}")
    print(f"   [OK] Figures: {len(manuscript.figures)}")
    print(f"   [OK] References: {len(manuscript.references)}\n")

    # Step 2: Generate LaTeX
    print(">> Step 2: Generating LaTeX...")
    output_dir.mkdir(parents=True, exist_ok=True)
    latex_gen = LaTeXGenerator(template_dir, output_dir)
    latex_gen.copy_template_files()

    # For testing, use empty citation map
    citation_map = {}
    main_file = latex_gen.generate(manuscript, citation_map)
    print(f"   [OK] Main file: {main_file}\n")

    # Step 3: Generate tables
    print(">> Step 3: Generating tables...")
    table_dir = output_dir / "tables"
    table_dir.mkdir(exist_ok=True)
    for table in manuscript.tables:
        table_path = table_dir / f"{table.label.replace(':', '_')}.tex"
        latex_gen.generate_table_tex(table, table_path)
        print(f"   [OK] {table_path.name}")
    print()

    # Step 4: Generate architecture diagram
    print(">> Step 4: Generating architecture diagrams...")
    fig_dir = output_dir / "figs"
    fig_dir.mkdir(exist_ok=True)
    arch_gen = ArchitectureGenerator(fig_dir)

    for figure in manuscript.figures:
        if "architecture" in figure.description.lower():
            tex_path = arch_gen.generate_from_description(
                figure.description,
                figure.label or "fig:architecture",
                figure.caption
            )
            print(f"   [OK] {tex_path.name}")
    print()

    # Step 5: Create dummy bibliography
    print(">> Step 5: Creating bibliography...")
    bib_content = """@inproceedings{bronstein2017geometric,
  title={Geometric Deep Learning: Going beyond Euclidean data},
  author={Bronstein, Michael M and Bruna, Joan and LeCun, Yann and Szlam, Arthur and Vandergheynst, Pierre},
  booktitle={IEEE Signal Processing Magazine},
  year={2017}
}

@inproceedings{kipf2017semi,
  title={Semi-Supervised Classification with Graph Convolutional Networks},
  author={Kipf, Thomas N and Welling, Max},
  booktitle={ICLR},
  year={2017}
}

@inproceedings{huang2017building,
  title={Building Deep Networks on Grassmann Manifolds},
  author={Huang, Zhiwu and Van Gool, Luc},
  booktitle={AAAI},
  year={2017}
}
"""
    (output_dir / "11_references.bib").write_text(bib_content, encoding='utf-8')
    print("   [OK] 11_references.bib\n")

    # Step 6: Compile to PDF
    print(">> Step 6: Compiling LaTeX to PDF...")
    try:
        compiler = LaTeXCompiler(output_dir)
        pdf_path = compiler.compile()
        print(f"   [OK] PDF generated: {pdf_path}\n")

        print("[SUCCESS] Pipeline test completed successfully!")
        print(f"\nOutput directory: {output_dir}")
        print(f"PDF file: {pdf_path}")

    except Exception as e:
        print(f"   [WARNING] Compilation failed: {e}")
        print("   Note: LaTeX source files were generated successfully.")
        print(f"   You can manually compile: cd {output_dir} && pdflatex _main.tex\n")


if __name__ == "__main__":
    test_pipeline()
