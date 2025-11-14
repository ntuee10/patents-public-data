"""
Export Module - Exports patent applications to Markdown, LaTeX, and Word formats.
"""

from pathlib import Path
from typing import Optional
import logging
from datetime import datetime

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logging.warning("python-docx not available. Word export will be limited.")

try:
    from pylatex import Document as LatexDocument, Section, Subsection, Command, Package
    from pylatex.utils import NoEscape, bold
    LATEX_AVAILABLE = True
except ImportError:
    LATEX_AVAILABLE = False
    logging.warning("pylatex not available. LaTeX export will be limited.")

from models import PatentDraft, FilingPackage
from config import Config

logger = logging.getLogger(__name__)


class MarkdownExporter:
    """Exports patent application to Markdown format."""

    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize Markdown exporter."""
        self.output_dir = output_dir or (Config.OUTPUT_DIRECTORY / "final")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export(self, patent_draft: PatentDraft, filename: Optional[str] = None) -> Path:
        """
        Export patent draft to Markdown.

        Args:
            patent_draft: PatentDraft to export
            filename: Optional filename (auto-generated if not provided)

        Returns:
            Path to exported file
        """
        if filename is None:
            safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in patent_draft.title)
            filename = f"{safe_title}_v{patent_draft.draft_version}.md"

        filepath = self.output_dir / filename

        logger.info(f"Exporting patent to Markdown: {filepath}")

        # Generate Markdown content
        content = self._generate_markdown(patent_draft)

        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        logger.info(f"Markdown export complete: {filepath}")
        return filepath

    def _generate_markdown(self, patent: PatentDraft) -> str:
        """Generate Markdown content."""
        lines = []

        # Title
        lines.append(f"# {patent.title}\n")
        lines.append(f"**Patent Application Draft** | Version {patent.draft_version} | {datetime.now().strftime('%Y-%m-%d')}\n")
        lines.append("---\n")

        # Abstract
        lines.append("## Abstract\n")
        lines.append(f"{patent.abstract}\n")
        lines.append("---\n")

        # Technical Field
        lines.append("## Field of the Invention\n")
        lines.append(f"This invention relates to the field of {patent.technical_field}.\n")

        # Background
        lines.append("## Background of the Invention\n")
        lines.append(f"{patent.background}\n")

        # Summary
        lines.append("## Summary of the Invention\n")
        lines.append(f"{patent.summary}\n")

        # Brief Description of Drawings
        if patent.brief_description_of_drawings:
            lines.append("## Brief Description of the Drawings\n")
            lines.append(f"{patent.brief_description_of_drawings}\n")

        # Figures
        if patent.figures:
            lines.append("### Figures\n")
            for fig in patent.figures:
                lines.append(f"**FIG. {fig.figure_number}**: {fig.description}\n")
                if fig.file_path and Path(fig.file_path).exists():
                    lines.append(f"![FIG. {fig.figure_number}]({fig.file_path})\n")
                lines.append("")

        # Detailed Description
        lines.append("## Detailed Description of the Invention\n")
        lines.append(f"{patent.detailed_description}\n")

        # Claims
        lines.append("## Claims\n")
        for claim in patent.claims:
            claim_type_marker = "**[Independent]**" if claim.claim_type == "independent" else f"[Dependent on {claim.depends_on}]"
            lines.append(f"**{claim.claim_number}.** {claim_type_marker} {claim.claim_text}\n")

        # Examples
        if patent.examples:
            lines.append("## Examples\n")
            lines.append(f"{patent.examples}\n")

        # Prior Art References
        if patent.prior_art_references:
            lines.append("## Prior Art References\n")
            for i, art in enumerate(patent.prior_art_references[:10], 1):
                lines.append(f"{i}. **{art.title}** ({art.publication_number or 'No number'}) - Similarity: {art.similarity_score:.2f}\n")

        # Metadata
        lines.append("---\n")
        lines.append("## Document Information\n")
        lines.append(f"- **Created**: {patent.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n")
        lines.append(f"- **Last Updated**: {patent.updated_at.strftime('%Y-%m-%d %H:%M:%S')}\n")
        lines.append(f"- **Draft Version**: {patent.draft_version}\n")
        lines.append(f"- **Total Claims**: {len(patent.claims)}\n")

        if patent.alice_test_result:
            lines.append(f"- **Alice Compliance**: {'✓ Pass' if patent.alice_test_result.alice_compliant else '✗ Needs Work'} (Confidence: {patent.alice_test_result.confidence_score:.1%})\n")

        return "\n".join(lines)


class LaTeXExporter:
    """Exports patent application to LaTeX format."""

    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize LaTeX exporter."""
        self.output_dir = output_dir or (Config.OUTPUT_DIRECTORY / "final")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export(self, patent_draft: PatentDraft, filename: Optional[str] = None) -> Path:
        """
        Export patent draft to LaTeX.

        Args:
            patent_draft: PatentDraft to export
            filename: Optional filename (auto-generated if not provided)

        Returns:
            Path to exported file
        """
        if not LATEX_AVAILABLE:
            logger.error("PyLaTeX not available. Using fallback LaTeX export.")
            return self._export_fallback(patent_draft, filename)

        if filename is None:
            safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in patent_draft.title)
            filename = f"{safe_title}_v{patent_draft.draft_version}"

        filepath = self.output_dir / filename

        logger.info(f"Exporting patent to LaTeX: {filepath}.tex")

        # Create LaTeX document
        doc = LatexDocument(documentclass='article')

        # Add packages
        doc.packages.append(Package('geometry', options=['margin=1in']))
        doc.packages.append(Package('graphicx'))
        doc.packages.append(Package('enumitem'))
        doc.packages.append(Package('hyperref'))

        # Title
        doc.preamble.append(Command('title', patent_draft.title))
        doc.preamble.append(Command('author', 'Patent Application'))
        doc.preamble.append(Command('date', NoEscape(r'\today')))
        doc.append(NoEscape(r'\maketitle'))

        # Abstract
        with doc.create(Section('Abstract')):
            doc.append(patent_draft.abstract)

        # Field of Invention
        with doc.create(Section('Field of the Invention')):
            doc.append(f"This invention relates to the field of {patent_draft.technical_field}.")

        # Background
        with doc.create(Section('Background of the Invention')):
            doc.append(patent_draft.background)

        # Summary
        with doc.create(Section('Summary of the Invention')):
            doc.append(patent_draft.summary)

        # Brief Description of Drawings
        if patent_draft.brief_description_of_drawings:
            with doc.create(Section('Brief Description of the Drawings')):
                doc.append(patent_draft.brief_description_of_drawings)

        # Detailed Description
        with doc.create(Section('Detailed Description of the Invention')):
            doc.append(patent_draft.detailed_description)

        # Claims
        with doc.create(Section('Claims')):
            for claim in patent_draft.claims:
                claim_label = "Independent" if claim.claim_type == "independent" else f"Dependent on claim {claim.depends_on}"
                doc.append(NoEscape(f"\\textbf{{{claim.claim_number}.}} [{claim_label}] {claim.claim_text}\n\n"))

        # Examples
        if patent_draft.examples:
            with doc.create(Section('Examples')):
                doc.append(patent_draft.examples)

        # Generate PDF
        try:
            doc.generate_pdf(str(filepath), clean_tex=False)
            logger.info(f"LaTeX export complete: {filepath}.pdf")
            return Path(f"{filepath}.tex")
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            # At least save the .tex file
            doc.generate_tex(str(filepath))
            return Path(f"{filepath}.tex")

    def _export_fallback(self, patent_draft: PatentDraft, filename: Optional[str] = None) -> Path:
        """Fallback LaTeX export without pylatex."""
        if filename is None:
            safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in patent_draft.title)
            filename = f"{safe_title}_v{patent_draft.draft_version}.tex"

        filepath = self.output_dir / filename

        # Generate basic LaTeX
        content = self._generate_latex_content(patent_draft)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        logger.info(f"Fallback LaTeX export complete: {filepath}")
        return filepath

    def _generate_latex_content(self, patent: PatentDraft) -> str:
        """Generate LaTeX content manually."""
        lines = [
            r"\documentclass[11pt]{article}",
            r"\usepackage[margin=1in]{geometry}",
            r"\usepackage{graphicx}",
            r"\usepackage{enumitem}",
            r"\usepackage{hyperref}",
            r"",
            rf"\title{{{patent.title}}}",
            r"\author{Patent Application}",
            r"\date{\today}",
            r"",
            r"\begin{document}",
            r"\maketitle",
            r"",
            r"\section{Abstract}",
            patent.abstract,
            r"",
            r"\section{Field of the Invention}",
            f"This invention relates to the field of {patent.technical_field}.",
            r"",
            r"\section{Background of the Invention}",
            patent.background,
            r"",
            r"\section{Summary of the Invention}",
            patent.summary,
            r"",
        ]

        if patent.brief_description_of_drawings:
            lines.extend([
                r"\section{Brief Description of the Drawings}",
                patent.brief_description_of_drawings,
                r"",
            ])

        lines.extend([
            r"\section{Detailed Description of the Invention}",
            patent.detailed_description,
            r"",
            r"\section{Claims}",
            r"\begin{enumerate}",
        ])

        for claim in patent.claims:
            claim_label = "Independent" if claim.claim_type == "independent" else f"Dependent on claim {claim.depends_on}"
            lines.append(rf"\item [{claim_label}] {claim.claim_text}")

        lines.extend([
            r"\end{enumerate}",
            r"",
        ])

        if patent.examples:
            lines.extend([
                r"\section{Examples}",
                patent.examples,
                r"",
            ])

        lines.append(r"\end{document}")

        return "\n".join(lines)


class WordExporter:
    """Exports patent application to Word (DOCX) format."""

    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize Word exporter."""
        self.output_dir = output_dir or (Config.OUTPUT_DIRECTORY / "final")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export(self, patent_draft: PatentDraft, filename: Optional[str] = None) -> Path:
        """
        Export patent draft to Word.

        Args:
            patent_draft: PatentDraft to export
            filename: Optional filename (auto-generated if not provided)

        Returns:
            Path to exported file
        """
        if not DOCX_AVAILABLE:
            logger.error("python-docx not available. Cannot export to Word.")
            raise ImportError("python-docx is required for Word export")

        if filename is None:
            safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in patent_draft.title)
            filename = f"{safe_title}_v{patent_draft.draft_version}.docx"

        filepath = self.output_dir / filename

        logger.info(f"Exporting patent to Word: {filepath}")

        # Create Word document
        doc = Document()

        # Title
        title = doc.add_heading(patent_draft.title, 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Metadata
        meta = doc.add_paragraph(f"Patent Application Draft | Version {patent_draft.draft_version} | {datetime.now().strftime('%Y-%m-%d')}")
        meta.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.add_page_break()

        # Abstract
        doc.add_heading('Abstract', 1)
        doc.add_paragraph(patent_draft.abstract)

        # Field of Invention
        doc.add_heading('Field of the Invention', 1)
        doc.add_paragraph(f"This invention relates to the field of {patent_draft.technical_field}.")

        # Background
        doc.add_heading('Background of the Invention', 1)
        doc.add_paragraph(patent_draft.background)

        # Summary
        doc.add_heading('Summary of the Invention', 1)
        doc.add_paragraph(patent_draft.summary)

        # Brief Description of Drawings
        if patent_draft.brief_description_of_drawings:
            doc.add_heading('Brief Description of the Drawings', 1)
            doc.add_paragraph(patent_draft.brief_description_of_drawings)

            # Add figures
            if patent_draft.figures:
                for fig in patent_draft.figures:
                    if fig.file_path and Path(fig.file_path).exists():
                        try:
                            doc.add_picture(fig.file_path, width=Inches(5.0))
                            caption = doc.add_paragraph(f"FIG. {fig.figure_number}: {fig.description}")
                            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        except Exception as e:
                            logger.warning(f"Could not add figure {fig.figure_number}: {e}")

        doc.add_page_break()

        # Detailed Description
        doc.add_heading('Detailed Description of the Invention', 1)
        doc.add_paragraph(patent_draft.detailed_description)

        doc.add_page_break()

        # Claims
        doc.add_heading('Claims', 1)
        doc.add_paragraph("What is claimed is:")

        for claim in patent_draft.claims:
            claim_para = doc.add_paragraph(style='List Number')
            claim_type_text = "Independent" if claim.claim_type == "independent" else f"(Dep. on {claim.depends_on})"
            claim_para.add_run(f"[{claim_type_text}] ").bold = True
            claim_para.add_run(claim.claim_text)

        # Examples
        if patent_draft.examples:
            doc.add_page_break()
            doc.add_heading('Examples', 1)
            doc.add_paragraph(patent_draft.examples)

        # Save document
        doc.save(filepath)

        logger.info(f"Word export complete: {filepath}")
        return filepath


class PatentExporter:
    """Main exporter that handles all formats."""

    def __init__(self, output_dir: Optional[Path] = None):
        """Initialize patent exporter."""
        self.output_dir = output_dir or Config.OUTPUT_DIRECTORY
        self.markdown_exporter = MarkdownExporter(output_dir)
        self.latex_exporter = LaTeXExporter(output_dir)
        self.word_exporter = WordExporter(output_dir)

    def export_all_formats(
        self,
        filing_package: FilingPackage
    ) -> FilingPackage:
        """
        Export patent to all formats.

        Args:
            filing_package: FilingPackage to export

        Returns:
            Updated FilingPackage with export paths
        """
        logger.info("Exporting patent to all formats")

        patent_draft = filing_package.patent_draft

        # Export to Markdown
        try:
            md_path = self.markdown_exporter.export(patent_draft)
            filing_package.markdown_path = str(md_path)
        except Exception as e:
            logger.error(f"Markdown export failed: {e}")

        # Export to LaTeX
        try:
            latex_path = self.latex_exporter.export(patent_draft)
            filing_package.latex_path = str(latex_path)
        except Exception as e:
            logger.error(f"LaTeX export failed: {e}")

        # Export to Word
        try:
            word_path = self.word_exporter.export(patent_draft)
            filing_package.word_path = str(word_path)
        except Exception as e:
            logger.error(f"Word export failed: {e}")

        logger.info("Export to all formats complete")

        return filing_package
