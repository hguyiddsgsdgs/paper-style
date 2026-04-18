"""Generate model architecture diagrams from text descriptions."""

import re
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class LayerSpec:
    """Specification for a neural network layer."""
    name: str
    layer_type: str  # 'conv', 'fc', 'pool', 'norm', 'activation'
    params: Dict[str, Any]


class ArchitectureGenerator:
    """Generate TikZ-based architecture diagrams for neural networks."""

    def __init__(self, output_dir: Path):
        """Initialize architecture generator.

        Args:
            output_dir: Directory to save generated .tex files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_from_description(
        self,
        description: str,
        label: str,
        caption: str = ""
    ) -> Path:
        """Generate architecture diagram from text description.

        Args:
            description: Natural language description of architecture
            label: Figure label
            caption: Figure caption

        Returns:
            Path to generated .tex file
        """
        # Parse description to extract layers
        layers = self._parse_description(description)

        # Generate TikZ code
        tikz_code = self._generate_tikz(layers, caption)

        # Save to file
        filename = f"{label.replace(':', '_')}.tex"
        output_path = self.output_dir / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(tikz_code)

        return output_path

    def _parse_description(self, description: str) -> List[LayerSpec]:
        """Parse text description to extract layer specifications."""
        layers = []

        # Common patterns
        conv_pattern = r'(\d+)[-\s]*(layer|conv|convolutional).*?(\d+).*?(channel|filter)'
        fc_pattern = r'(fully[-\s]*connected|dense|fc|linear).*?(\d+)'
        pool_pattern = r'(max[-\s]*pool|avg[-\s]*pool|pooling)'
        norm_pattern = r'(batch[-\s]*norm|layer[-\s]*norm|norm)'
        activation_pattern = r'(relu|gelu|sigmoid|tanh|softmax)'

        lines = description.lower().split('\n')

        for line in lines:
            # Detect convolutional layers
            conv_match = re.search(conv_pattern, line)
            if conv_match:
                num_layers = int(conv_match.group(1)) if conv_match.group(1) else 1
                channels = int(conv_match.group(3))
                layers.append(LayerSpec(
                    name=f"Conv",
                    layer_type='conv',
                    params={'channels': channels, 'count': num_layers}
                ))

            # Detect fully connected layers
            fc_match = re.search(fc_pattern, line)
            if fc_match:
                units = int(fc_match.group(2))
                layers.append(LayerSpec(
                    name="FC",
                    layer_type='fc',
                    params={'units': units}
                ))

            # Detect pooling
            if re.search(pool_pattern, line):
                layers.append(LayerSpec(
                    name="Pool",
                    layer_type='pool',
                    params={}
                ))

            # Detect normalization
            if re.search(norm_pattern, line):
                layers.append(LayerSpec(
                    name="Norm",
                    layer_type='norm',
                    params={}
                ))

            # Detect activation
            act_match = re.search(activation_pattern, line)
            if act_match:
                layers.append(LayerSpec(
                    name=act_match.group(1).upper(),
                    layer_type='activation',
                    params={}
                ))

        return layers if layers else self._default_architecture()

    def _default_architecture(self) -> List[LayerSpec]:
        """Return a default architecture if parsing fails."""
        return [
            LayerSpec("Input", "input", {}),
            LayerSpec("Conv", "conv", {'channels': 64}),
            LayerSpec("ReLU", "activation", {}),
            LayerSpec("Pool", "pool", ),
            LayerSpec("FC", "fc", {'units': 128}),
            LayerSpec("Output", "output", {}),
        ]

    def _generate_tikz(self, layers: List[LayerSpec], caption: str) -> str:
        """Generate TikZ code for architecture diagram.

        Args:
            layers: List of layer specifications
            caption: Figure caption

        Returns:
            Complete LaTeX/TikZ code
        """
        tikz_header = r"""\begin{figure}[t]
\centering
\begin{tikzpicture}[
    node distance=1.5cm,
    layer/.style={rectangle, draw=black, thick, minimum height=1.2cm, minimum width=2cm, align=center, fill=blue!20},
    conv/.style={layer, fill=blue!30},
    fc/.style={layer, fill=green!30},
    pool/.style={layer, fill=orange!30, minimum width=1.5cm},
    norm/.style={layer, fill=yellow!30, minimum width=1.5cm},
    activation/.style={layer, fill=red!20, minimum width=1.5cm},
    arrow/.style={->, >=stealth, thick}
]
"""

        tikz_body = ""
        prev_node = None

        for i, layer in enumerate(layers):
            node_name = f"layer{i}"

            # Determine style
            style = layer.layer_type
            if style not in ['conv', 'fc', 'pool', 'norm', 'activation']:
                style = 'layer'

            # Create label
            if layer.layer_type == 'conv':
                label = f"{layer.name}\\\\{layer.params.get('channels', '')} ch"
            elif layer.layer_type == 'fc':
                label = f"{layer.name}\\\\{layer.params.get('units', '')} units"
            else:
                label = layer.name

            # Position
            if i == 0:
                position = ""
            else:
                position = f"below of={prev_node}"

            tikz_body += f"\\node[{style}] ({node_name}) [{position}] {{{label}}};\n"

            # Add arrow from previous layer
            if prev_node:
                tikz_body += f"\\draw[arrow] ({prev_node}) -- ({node_name});\n"

            prev_node = node_name

        tikz_footer = r"""\end{tikzpicture}
\caption{""" + caption + r"""}
\label{fig:architecture}
\end{figure}
"""

        return tikz_header + tikz_body + tikz_footer

    def generate_simple_flowchart(
        self,
        steps: List[str],
        label: str,
        caption: str = ""
    ) -> Path:
        """Generate a simple flowchart diagram.

        Args:
            steps: List of step descriptions
            label: Figure label
            caption: Figure caption

        Returns:
            Path to generated .tex file
        """
        tikz_code = r"""\begin{figure}[t]
\centering
\begin{tikzpicture}[
    node distance=1.2cm,
    box/.style={rectangle, draw=black, thick, minimum height=0.8cm, minimum width=3cm, align=center, fill=blue!10},
    arrow/.style={->, >=stealth, thick}
]
"""

        prev_node = None
        for i, step in enumerate(steps):
            node_name = f"step{i}"
            position = "" if i == 0 else f"below of={prev_node}"

            tikz_code += f"\\node[box] ({node_name}) [{position}] {{{step}}};\n"

            if prev_node:
                tikz_code += f"\\draw[arrow] ({prev_node}) -- ({node_name});\n"

            prev_node = node_name

        tikz_code += r"""\end{tikzpicture}
\caption{""" + caption + r"""}
\label{""" + label + r"""}
\end{figure}
"""

        filename = f"{label.replace(':', '_')}.tex"
        output_path = self.output_dir / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(tikz_code)

        return output_path

    def generate_block_diagram(
        self,
        blocks: Dict[str, List[str]],
        label: str,
        caption: str = ""
    ) -> Path:
        """Generate a block diagram with grouped components.

        Args:
            blocks: Dictionary mapping block names to component lists
            label: Figure label
            caption: Figure caption

        Returns:
            Path to generated .tex file
        """
        tikz_code = r"""\begin{figure*}[t]
\centering
\begin{tikzpicture}[
    node distance=0.5cm and 2cm,
    block/.style={rectangle, draw=black, thick, minimum height=2cm, minimum width=2.5cm, align=center, fill=blue!10},
    component/.style={rectangle, draw=black, minimum height=0.6cm, minimum width=2cm, align=center, fill=white},
    arrow/.style={->, >=stealth, thick}
]
"""

        block_nodes = []
        x_pos = 0

        for block_name, components in blocks.items():
            block_node = f"block_{block_name.replace(' ', '_')}"
            block_nodes.append(block_node)

            # Create block container
            tikz_code += f"\\node[block] ({block_node}) at ({x_pos},0) {{\n"
            tikz_code += f"  \\textbf{{{block_name}}}\n"
            tikz_code += "};\n"

            # Add components inside block
            y_offset = -0.8
            for comp in components:
                tikz_code += f"\\node[component] at ({x_pos},{y_offset}) {{{comp}}};\n"
                y_offset -= 0.7

            x_pos += 4

        # Connect blocks
        for i in range(len(block_nodes) - 1):
            tikz_code += f"\\draw[arrow] ({block_nodes[i]}) -- ({block_nodes[i+1]});\n"

        tikz_code += r"""\end{tikzpicture}
\caption{""" + caption + r"""}
\label{""" + label + r"""}
\end{figure*}
"""

        filename = f"{label.replace(':', '_')}.tex"
        output_path = self.output_dir / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(tikz_code)

        return output_path
