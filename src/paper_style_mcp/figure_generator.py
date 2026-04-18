"""Academic-style figure generation with matplotlib and seaborn."""

import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from PIL import Image

# Academic publication style settings
ACADEMIC_STYLE = {
    'figure.dpi': 600,
    'savefig.dpi': 600,
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 10,
    'axes.labelsize': 10,
    'axes.titlesize': 11,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.figsize': (3.5, 2.5),  # Single column width
    'axes.linewidth': 0.8,
    'grid.linewidth': 0.5,
    'lines.linewidth': 1.5,
    'patch.linewidth': 0.5,
    'xtick.major.width': 0.8,
    'ytick.major.width': 0.8,
    'text.usetex': False,  # Set True if LaTeX is available
}

# Professional color palettes for academic papers
ACADEMIC_COLORS = {
    'nature': ['#E64B35', '#4DBBD5', '#00A087', '#3C5488', '#F39B7F', '#8491B4'],
    'science': ['#3B4992', '#EE0000', '#008B45', '#631879', '#008280', '#BB0021'],
    'default': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b'],
}


class FigureGenerator:
    """Generate publication-quality figures for academic papers."""

    def __init__(self, output_dir: Path, style: str = 'nature'):
        """Initialize figure generator.

        Args:
            output_dir: Directory to save generated figures
            style: Color palette style ('nature', 'science', 'default')
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.style = style
        self.colors = ACADEMIC_COLORS.get(style, ACADEMIC_COLORS['default'])

        # Apply academic style
        plt.style.use('seaborn-v0_8-paper')
        plt.rcParams.update(ACADEMIC_STYLE)

    def generate_figure(
        self,
        figure_type: str,
        data: Dict[str, Any],
        label: str,
        caption: str = ""
    ) -> Path:
        """Generate a figure based on type and data.

        Args:
            figure_type: Type of figure ('line', 'bar', 'scatter', 'heatmap', 'box')
            data: Data dictionary with plot parameters
            label: Figure label (e.g., 'fig:results')
            caption: Figure caption

        Returns:
            Path to saved figure file
        """
        fig, ax = plt.subplots(figsize=ACADEMIC_STYLE['figure.figsize'])

        if figure_type == 'line':
            self._plot_line(ax, data)
        elif figure_type == 'bar':
            self._plot_bar(ax, data)
        elif figure_type == 'scatter':
            self._plot_scatter(ax, data)
        elif figure_type == 'heatmap':
            self._plot_heatmap(ax, data)
        elif figure_type == 'box':
            self._plot_box(ax, data)
        else:
            raise ValueError(f"Unknown figure type: {figure_type}")

        # Apply final styling
        self._apply_academic_styling(ax, data)

        # Save figure
        filename = f"{label.replace(':', '_')}.pdf"
        output_path = self.output_dir / filename

        plt.tight_layout()
        plt.savefig(output_path, format='pdf', bbox_inches='tight', dpi=600)
        plt.close(fig)

        return output_path

    def _plot_line(self, ax: plt.Axes, data: Dict[str, Any]) -> None:
        """Generate line plot."""
        x_data = data.get('x', [])
        y_data = data.get('y', [])

        if isinstance(y_data[0], list):
            # Multiple lines
            for i, y in enumerate(y_data):
                label = data.get('labels', [f'Series {i+1}'])[i]
                ax.plot(x_data, y, label=label, color=self.colors[i % len(self.colors)],
                       marker='o', markersize=4, linewidth=1.5)
        else:
            # Single line
            ax.plot(x_data, y_data, color=self.colors[0], marker='o',
                   markersize=4, linewidth=1.5)

        if data.get('labels'):
            ax.legend(frameon=True, fancybox=False, edgecolor='black',
                     framealpha=1, loc='best')

    def _plot_bar(self, ax: plt.Axes, data: Dict[str, Any]) -> None:
        """Generate bar plot."""
        x_labels = data.get('x_labels', [])
        y_data = data.get('y', [])

        if isinstance(y_data[0], list):
            # Grouped bar chart
            x = np.arange(len(x_labels))
            width = 0.8 / len(y_data)

            for i, y in enumerate(y_data):
                label = data.get('labels', [f'Group {i+1}'])[i]
                offset = (i - len(y_data)/2 + 0.5) * width
                ax.bar(x + offset, y, width, label=label,
                      color=self.colors[i % len(self.colors)],
                      edgecolor='black', linewidth=0.5)

            ax.set_xticks(x)
            ax.set_xticklabels(x_labels)
            ax.legend(frameon=True, fancybox=False, edgecolor='black')
        else:
            # Simple bar chart
            ax.bar(x_labels, y_data, color=self.colors[0],
                  edgecolor='black', linewidth=0.5)

    def _plot_scatter(self, ax: plt.Axes, data: Dict[str, Any]) -> None:
        """Generate scatter plot."""
        x_data = data.get('x', [])
        y_data = data.get('y', [])

        ax.scatter(x_data, y_data, c=self.colors[0], s=30,
                  alpha=0.7, edgecolors='black', linewidth=0.5)

    def _plot_heatmap(self, ax: plt.Axes, data: Dict[str, Any]) -> None:
        """Generate heatmap."""
        matrix = np.array(data.get('matrix', []))

        im = ax.imshow(matrix, cmap='RdYlBu_r', aspect='auto')

        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.outline.set_linewidth(0.5)

        # Set ticks
        if 'x_labels' in data:
            ax.set_xticks(np.arange(len(data['x_labels'])))
            ax.set_xticklabels(data['x_labels'], rotation=45, ha='right')
        if 'y_labels' in data:
            ax.set_yticks(np.arange(len(data['y_labels'])))
            ax.set_yticklabels(data['y_labels'])

    def _plot_box(self, ax: plt.Axes, data: Dict[str, Any]) -> None:
        """Generate box plot."""
        box_data = data.get('data', [])
        labels = data.get('labels', [f'Box {i+1}' for i in range(len(box_data))])

        bp = ax.boxplot(box_data, labels=labels, patch_artist=True,
                       widths=0.6, showfliers=True)

        # Color boxes
        for patch, color in zip(bp['boxes'], self.colors):
            patch.set_facecolor(color)
            patch.set_edgecolor('black')
            patch.set_linewidth(0.8)

    def _apply_academic_styling(self, ax: plt.Axes, data: Dict[str, Any]) -> None:
        """Apply final academic styling to axes."""
        # Set labels
        if 'xlabel' in data:
            ax.set_xlabel(data['xlabel'])
        if 'ylabel' in data:
            ax.set_ylabel(data['ylabel'])
        if 'title' in data:
            ax.set_title(data['title'], fontweight='bold')

        # Grid
        if data.get('grid', True):
            ax.grid(True, alpha=0.3, linestyle='--', linewidth=0.5)
            ax.set_axisbelow(True)

        # Spines
        for spine in ax.spines.values():
            spine.set_linewidth(0.8)
            spine.set_color('black')

    def generate_comparison_table_figure(
        self,
        df: pd.DataFrame,
        label: str,
        highlight_best: bool = True
    ) -> Path:
        """Generate a visual table figure from DataFrame.

        Args:
            df: DataFrame with comparison data
            label: Figure label
            highlight_best: Whether to highlight best values

        Returns:
            Path to saved figure
        """
        fig, ax = plt.subplots(figsize=(7, len(df) * 0.4 + 1))
        ax.axis('tight')
        ax.axis('off')

        # Create table
        table = ax.table(cellText=df.values, colLabels=df.columns,
                        rowLabels=df.index, cellLoc='center',
                        loc='center')

        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 1.5)

        # Style header
        for i in range(len(df.columns)):
            cell = table[(0, i)]
            cell.set_facecolor('#E8E8E8')
            cell.set_text_props(weight='bold')

        # Highlight best values if requested
        if highlight_best:
            for col_idx in range(len(df.columns)):
                try:
                    col_data = pd.to_numeric(df.iloc[:, col_idx])
                    best_idx = col_data.idxmax()
                    row_idx = df.index.get_loc(best_idx) + 1
                    cell = table[(row_idx, col_idx)]
                    cell.set_facecolor('#D4EDDA')
                    cell.set_text_props(weight='bold')
                except:
                    pass

        filename = f"{label.replace(':', '_')}.pdf"
        output_path = self.output_dir / filename

        plt.savefig(output_path, format='pdf', bbox_inches='tight', dpi=600)
        plt.close(fig)

        return output_path
