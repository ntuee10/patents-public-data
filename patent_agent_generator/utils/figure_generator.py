"""
Figure Generation Module - Creates professional patent figures.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import logging

try:
    import graphviz
    GRAPHVIZ_AVAILABLE = True
except ImportError:
    GRAPHVIZ_AVAILABLE = False
    logging.warning("Graphviz not available. Some figure types will be limited.")

from models import PatentFigure, InventionProfile
from config import Config

logger = logging.getLogger(__name__)


class FigureGenerator:
    """Generates professional patent figures."""

    def __init__(self, output_dir: Optional[Path] = None):
        """
        Initialize figure generator.

        Args:
            output_dir: Directory to save figures (defaults to config)
        """
        self.output_dir = output_dir or (Config.OUTPUT_DIRECTORY / "figures")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.dpi = Config.FIGURE_DPI
        self.format = Config.FIGURE_FORMAT

    def generate_all_figures(
        self,
        figures_spec: List[PatentFigure],
        invention: InventionProfile
    ) -> List[PatentFigure]:
        """
        Generate all figures for a patent application.

        Args:
            figures_spec: List of PatentFigure specifications
            invention: InventionProfile for context

        Returns:
            Updated list of PatentFigures with file paths
        """
        logger.info(f"Generating {len(figures_spec)} figures")

        updated_figures = []

        for fig_spec in figures_spec:
            try:
                file_path = self.generate_figure(fig_spec, invention)
                fig_spec.file_path = str(file_path)
                updated_figures.append(fig_spec)
                logger.info(f"Generated FIG. {fig_spec.figure_number}: {file_path}")
            except Exception as e:
                logger.error(f"Error generating FIG. {fig_spec.figure_number}: {e}")
                updated_figures.append(fig_spec)

        return updated_figures

    def generate_figure(
        self,
        fig_spec: PatentFigure,
        invention: InventionProfile
    ) -> Path:
        """
        Generate a single figure.

        Args:
            fig_spec: PatentFigure specification
            invention: InventionProfile for context

        Returns:
            Path to generated figure
        """
        figure_type = fig_spec.figure_type

        if figure_type == "block_diagram":
            return self.create_block_diagram(fig_spec, invention)
        elif figure_type == "flowchart":
            return self.create_flowchart(fig_spec, invention)
        elif figure_type == "architecture":
            return self.create_architecture_diagram(fig_spec, invention)
        elif figure_type == "graph":
            return self.create_performance_graph(fig_spec, invention)
        elif figure_type == "data_flow":
            return self.create_data_flow_diagram(fig_spec, invention)
        else:
            # Default: simple block diagram
            return self.create_block_diagram(fig_spec, invention)

    def create_block_diagram(
        self,
        fig_spec: PatentFigure,
        invention: InventionProfile
    ) -> Path:
        """Create a block diagram."""
        fig, ax = plt.subplots(figsize=(10, 8), dpi=self.dpi)

        # Use elements from figure spec or invention hardware
        elements = fig_spec.elements or [
            comp.name for comp in invention.hardware_components[:6]
        ]

        if not elements:
            elements = ["Input", "Processing Unit", "GPU", "Memory", "Controller", "Output"]

        # Calculate grid layout
        num_elements = len(elements)
        cols = min(3, num_elements)
        rows = (num_elements + cols - 1) // cols

        # Draw blocks
        block_width = 2.0
        block_height = 0.8
        spacing_x = 3.0
        spacing_y = 1.5

        for i, element in enumerate(elements):
            row = i // cols
            col = i % cols

            x = col * spacing_x
            y = (rows - 1 - row) * spacing_y

            # Draw rectangle
            rect = patches.FancyBboxPatch(
                (x, y), block_width, block_height,
                boxstyle="round,pad=0.05",
                edgecolor='black',
                facecolor='lightblue',
                linewidth=2
            )
            ax.add_patch(rect)

            # Add label
            ax.text(
                x + block_width / 2, y + block_height / 2,
                element,
                ha='center', va='center',
                fontsize=10,
                weight='bold',
                wrap=True
            )

            # Draw arrows to next element
            if i < num_elements - 1:
                next_row = (i + 1) // cols
                next_col = (i + 1) % cols

                if next_col == 0 and col == cols - 1:
                    # Wrap to next row
                    ax.arrow(
                        x + block_width / 2, y,
                        0, -spacing_y + block_height + 0.2,
                        head_width=0.15, head_length=0.1,
                        fc='black', ec='black'
                    )
                else:
                    # Same row
                    ax.arrow(
                        x + block_width, y + block_height / 2,
                        spacing_x - block_width - 0.2, 0,
                        head_width=0.15, head_length=0.1,
                        fc='black', ec='black'
                    )

        # Set axis properties
        ax.set_xlim(-0.5, cols * spacing_x)
        ax.set_ylim(-0.5, rows * spacing_y + 0.5)
        ax.set_aspect('equal')
        ax.axis('off')

        plt.title(f"FIG. {fig_spec.figure_number}: {fig_spec.title}", fontsize=14, weight='bold')
        plt.tight_layout()

        # Save figure
        filename = f"fig_{fig_spec.figure_number}_block_diagram.{self.format}"
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=self.dpi, bbox_inches='tight', facecolor='white')
        plt.close()

        return filepath

    def create_flowchart(
        self,
        fig_spec: PatentFigure,
        invention: InventionProfile
    ) -> Path:
        """Create a flowchart using Graphviz."""
        if not GRAPHVIZ_AVAILABLE:
            logger.warning("Graphviz not available, creating simplified flowchart")
            return self.create_simplified_flowchart(fig_spec, invention)

        # Create graphviz flowchart
        dot = graphviz.Digraph(comment=fig_spec.title)
        dot.attr(rankdir='TB', size='8,10')
        dot.attr('node', shape='box', style='rounded,filled', fillcolor='lightblue')

        # Use elements or create generic steps
        steps = fig_spec.elements or [
            "Start",
            "Input Data",
            "Process on GPU",
            "Analyze Results",
            "Output",
            "End"
        ]

        # Add nodes
        for i, step in enumerate(steps):
            if i == 0:
                dot.node(f"step{i}", step, shape='ellipse', fillcolor='lightgreen')
            elif i == len(steps) - 1:
                dot.node(f"step{i}", step, shape='ellipse', fillcolor='lightcoral')
            else:
                dot.node(f"step{i}", step)

        # Add edges
        for i in range(len(steps) - 1):
            dot.edge(f"step{i}", f"step{i+1}")

        # Render
        filename = f"fig_{fig_spec.figure_number}_flowchart"
        filepath = self.output_dir / filename
        dot.render(filepath, format=self.format, cleanup=True)

        return Path(f"{filepath}.{self.format}")

    def create_simplified_flowchart(
        self,
        fig_spec: PatentFigure,
        invention: InventionProfile
    ) -> Path:
        """Create simplified flowchart without Graphviz."""
        fig, ax = plt.subplots(figsize=(8, 10), dpi=self.dpi)

        steps = fig_spec.elements or [
            "Start",
            "Input Data",
            "Process",
            "Output",
            "End"
        ]

        box_width = 3.0
        box_height = 0.6
        y_spacing = 1.2
        x_center = 4.0

        for i, step in enumerate(steps):
            y = 10 - i * y_spacing

            # Determine shape
            if i == 0 or i == len(steps) - 1:
                # Ellipse for start/end
                ellipse = patches.Ellipse(
                    (x_center, y), box_width, box_height,
                    edgecolor='black', facecolor='lightgreen' if i == 0 else 'lightcoral',
                    linewidth=2
                )
                ax.add_patch(ellipse)
            else:
                # Rectangle for process
                rect = patches.FancyBboxPatch(
                    (x_center - box_width/2, y - box_height/2),
                    box_width, box_height,
                    boxstyle="round,pad=0.05",
                    edgecolor='black', facecolor='lightblue',
                    linewidth=2
                )
                ax.add_patch(rect)

            # Add text
            ax.text(x_center, y, step, ha='center', va='center', fontsize=10, weight='bold')

            # Add arrow to next step
            if i < len(steps) - 1:
                ax.arrow(
                    x_center, y - box_height/2 - 0.05,
                    0, -(y_spacing - box_height - 0.1),
                    head_width=0.2, head_length=0.1,
                    fc='black', ec='black'
                )

        ax.set_xlim(0, 8)
        ax.set_ylim(0, 11)
        ax.axis('off')

        plt.title(f"FIG. {fig_spec.figure_number}: {fig_spec.title}", fontsize=14, weight='bold')
        plt.tight_layout()

        filename = f"fig_{fig_spec.figure_number}_flowchart.{self.format}"
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=self.dpi, bbox_inches='tight', facecolor='white')
        plt.close()

        return filepath

    def create_architecture_diagram(
        self,
        fig_spec: PatentFigure,
        invention: InventionProfile
    ) -> Path:
        """Create system architecture diagram."""
        # Similar to block diagram but with layered architecture
        fig, ax = plt.subplots(figsize=(12, 8), dpi=self.dpi)

        # Define layers
        layers = [
            {"name": "Application Layer", "components": ["User Interface", "API"]},
            {"name": "Processing Layer", "components": ["GPU Processing", "CPU Processing", "Controller"]},
            {"name": "Data Layer", "components": ["Memory", "Storage", "Cache"]},
        ]

        layer_height = 2.0
        layer_spacing = 0.5
        total_height = len(layers) * layer_height + (len(layers) - 1) * layer_spacing

        for i, layer in enumerate(layers):
            y = total_height - i * (layer_height + layer_spacing)

            # Draw layer background
            layer_rect = patches.Rectangle(
                (0, y - layer_height), 12, layer_height,
                edgecolor='black', facecolor='lightgray', linewidth=2, alpha=0.3
            )
            ax.add_patch(layer_rect)

            # Add layer name
            ax.text(0.5, y - 0.3, layer["name"], fontsize=12, weight='bold')

            # Add components
            num_comps = len(layer["components"])
            comp_width = 10 / num_comps if num_comps > 0 else 2.0

            for j, comp in enumerate(layer["components"]):
                x = 1 + j * (10 / num_comps)
                comp_rect = patches.FancyBboxPatch(
                    (x, y - layer_height + 0.3),
                    comp_width - 0.2, layer_height - 0.6,
                    boxstyle="round,pad=0.05",
                    edgecolor='black', facecolor='lightblue', linewidth=1.5
                )
                ax.add_patch(comp_rect)

                # Add component name
                ax.text(
                    x + comp_width/2 - 0.1, y - layer_height/2 + 0.15,
                    comp, ha='center', va='center', fontsize=9
                )

        ax.set_xlim(-0.5, 12.5)
        ax.set_ylim(-0.5, total_height + 0.5)
        ax.axis('off')

        plt.title(f"FIG. {fig_spec.figure_number}: {fig_spec.title}", fontsize=14, weight='bold')
        plt.tight_layout()

        filename = f"fig_{fig_spec.figure_number}_architecture.{self.format}"
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=self.dpi, bbox_inches='tight', facecolor='white')
        plt.close()

        return filepath

    def create_performance_graph(
        self,
        fig_spec: PatentFigure,
        invention: InventionProfile
    ) -> Path:
        """Create performance comparison graph."""
        fig, ax = plt.subplots(figsize=(10, 6), dpi=self.dpi)

        # Sample data showing improvement
        methods = ['Prior Art', 'CPU Only', 'Our Invention\n(GPU)']
        performance = [100, 200, 1000]  # Relative performance

        colors = ['lightcoral', 'lightyellow', 'lightgreen']
        bars = ax.bar(methods, performance, color=colors, edgecolor='black', linewidth=2)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}x',
                ha='center', va='bottom', fontsize=12, weight='bold'
            )

        ax.set_ylabel('Relative Performance', fontsize=12, weight='bold')
        ax.set_title(f'FIG. {fig_spec.figure_number}: {fig_spec.title}', fontsize=14, weight='bold')
        ax.grid(axis='y', alpha=0.3)

        plt.tight_layout()

        filename = f"fig_{fig_spec.figure_number}_performance.{self.format}"
        filepath = self.output_dir / filename
        plt.savefig(filepath, dpi=self.dpi, bbox_inches='tight', facecolor='white')
        plt.close()

        return filepath

    def create_data_flow_diagram(
        self,
        fig_spec: PatentFigure,
        invention: InventionProfile
    ) -> Path:
        """Create data flow diagram."""
        # Similar to flowchart but emphasizing data transformation
        return self.create_flowchart(fig_spec, invention)
