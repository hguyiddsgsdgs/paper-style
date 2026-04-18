"""LaTeX compiler for generating PDF output."""

import subprocess
from pathlib import Path
from typing import Optional, List
import shutil


class CompilationError(Exception):
    """Raised when LaTeX compilation fails."""
    pass


class LaTeXCompiler:
    """Compile LaTeX documents to PDF using pdflatex."""

    def __init__(self, working_dir: Path):
        """Initialize compiler.

        Args:
            working_dir: Directory containing LaTeX files
        """
        self.working_dir = Path(working_dir)

    def compile(self, main_file: str = "_main.tex", runs: int = 2) -> Path:
        """Compile LaTeX document to PDF.

        Args:
            main_file: Main .tex file name
            runs: Number of compilation runs (for references)

        Returns:
            Path to generated PDF file

        Raises:
            CompilationError: If compilation fails
        """
        main_path = self.working_dir / main_file
        if not main_path.exists():
            raise FileNotFoundError(f"Main file not found: {main_path}")

        # Check if pdflatex is available
        if not self._check_pdflatex():
            raise CompilationError("pdflatex not found. Please install MiKTeX or TeX Live.")

        # Run pdflatex multiple times for references
        for i in range(runs):
            self._run_pdflatex(main_file)

        # Run bibtex if .bib file exists
        bib_file = self.working_dir / "11_references.bib"
        if bib_file.exists():
            self._run_bibtex(main_file.replace('.tex', ''))
            # Recompile after bibtex
            self._run_pdflatex(main_file)
            self._run_pdflatex(main_file)

        # Check output
        pdf_file = self.working_dir / main_file.replace('.tex', '.pdf')
        if not pdf_file.exists():
            raise CompilationError("PDF generation failed")

        return pdf_file

    def _check_pdflatex(self) -> bool:
        """Check if pdflatex is available."""
        return shutil.which('pdflatex') is not None

    def _run_pdflatex(self, tex_file: str) -> None:
        """Run pdflatex on a .tex file.

        Args:
            tex_file: Name of .tex file

        Raises:
            CompilationError: If compilation fails
        """
        cmd = [
            'pdflatex',
            '-interaction=nonstopmode',
            '-halt-on-error',
            '-file-line-error',
            tex_file
        ]

        try:
            result = subprocess.run(
                cmd,
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                timeout=120
            )

            # Check for errors in output
            if result.returncode != 0:
                error_msg = self._extract_error(result.stdout)
                raise CompilationError(f"pdflatex failed: {error_msg}")

        except subprocess.TimeoutExpired:
            raise CompilationError("pdflatex timed out after 120 seconds")
        except Exception as e:
            raise CompilationError(f"Failed to run pdflatex: {e}")

    def _run_bibtex(self, aux_file: str) -> None:
        """Run bibtex on auxiliary file.

        Args:
            aux_file: Name of .aux file (without extension)
        """
        cmd = ['bibtex', aux_file]

        try:
            subprocess.run(
                cmd,
                cwd=self.working_dir,
                capture_output=True,
                text=True,
                timeout=30,
                check=False  # Don't raise on non-zero exit
            )
        except Exception as e:
            print(f"Warning: bibtex failed: {e}")

    def _extract_error(self, output: str) -> str:
        """Extract error message from pdflatex output.

        Args:
            output: pdflatex stdout

        Returns:
            Extracted error message
        """
        lines = output.split('\n')
        errors = []

        for i, line in enumerate(lines):
            if line.startswith('!'):
                # Error line
                errors.append(line)
                # Get next few lines for context
                for j in range(i+1, min(i+4, len(lines))):
                    if lines[j].strip():
                        errors.append(lines[j])

        if errors:
            return '\n'.join(errors[:10])  # First 10 error lines
        else:
            return "Unknown compilation error"

    def clean_auxiliary_files(self) -> None:
        """Remove auxiliary files generated during compilation."""
        extensions = ['.aux', '.log', '.out', '.bbl', '.blg', '.brf', '.toc', '.lof', '.lot']

        for ext in extensions:
            for file in self.working_dir.glob(f"*{ext}"):
                try:
                    file.unlink()
                except Exception:
                    pass

    def get_log_file(self) -> Optional[str]:
        """Get content of compilation log file.

        Returns:
            Log file content or None if not found
        """
        log_file = self.working_dir / "_main.log"
        if log_file.exists():
            return log_file.read_text(encoding='utf-8', errors='ignore')
        return None
