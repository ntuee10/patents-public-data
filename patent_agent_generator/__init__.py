"""
Patent Agent Generator - Automated USPTO Patent Application Generation System

A comprehensive multi-agent system for generating professional patent applications
with Alice Corp. v. CLS Bank compliance, prior art search, and USPTO examiner review.

Main components:
- Idea Capture Agent: Extracts invention details
- Prior Art Search: Semantic and keyword-based search
- Alice Analyzer: Patent eligibility analysis
- Patent Writer: USPTO-compliant drafting
- Examiner Agent: Professional review
- Filing Agent: Iterative improvements
- Figure Generator: Professional diagrams
- Exporters: Markdown, LaTeX, Word formats

Quick Start:
    >>> from orchestrator import PatentAgentOrchestrator
    >>> orchestrator = PatentAgentOrchestrator()
    >>> filing_package = await orchestrator.generate_patent_application(idea)

For more information, see README.md and QUICKSTART.md
"""

__version__ = "1.0.0"
__author__ = "Patent Agent Generator Team"

from .orchestrator import PatentAgentOrchestrator
from .config import Config

# Import agents
from .agents.idea_capture_agent import IdeaCaptureAgent
from .agents.alice_analyzer import AliceTestAnalyzer
from .agents.patent_writer_agent import PatentWriterAgent
from .agents.examiner_agent import USPTOExaminerAgent
from .agents.filing_agent import FilingAgent

# Import utilities
from .utils.prior_art_search import PriorArtSearcher
from .utils.figure_generator import FigureGenerator
from .utils.exporters import PatentExporter

# Import models
from .models import (
    InventionProfile,
    PatentDraft,
    ExaminationReport,
    FilingPackage,
    AliceTestResult,
    PriorArt,
    PatentClaim,
    PatentFigure,
)

__all__ = [
    # Main
    "PatentAgentOrchestrator",
    "Config",

    # Agents
    "IdeaCaptureAgent",
    "AliceTestAnalyzer",
    "PatentWriterAgent",
    "USPTOExaminerAgent",
    "FilingAgent",

    # Utilities
    "PriorArtSearcher",
    "FigureGenerator",
    "PatentExporter",

    # Models
    "InventionProfile",
    "PatentDraft",
    "ExaminationReport",
    "FilingPackage",
    "AliceTestResult",
    "PriorArt",
    "PatentClaim",
    "PatentFigure",
]
