"""
Data models for Patent Agent Generator.
Defines structured data formats for invention profiles, prior art, and patent documents.
"""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class TechnicalField(str, Enum):
    """Technical fields for patent classification."""
    SOFTWARE = "software"
    HARDWARE = "hardware"
    ELECTRICAL = "electrical"
    MECHANICAL = "mechanical"
    CHEMICAL = "chemical"
    BIOTECHNOLOGY = "biotechnology"
    ARTIFICIAL_INTELLIGENCE = "artificial_intelligence"
    QUANTUM_COMPUTING = "quantum_computing"
    SEMICONDUCTOR = "semiconductor"
    TELECOMMUNICATIONS = "telecommunications"
    OTHER = "other"


class HardwareComponent(BaseModel):
    """Hardware component specification."""
    name: str = Field(description="Name of hardware component")
    type: str = Field(description="Type (GPU, CPU, FPGA, ASIC, etc.)")
    purpose: str = Field(description="Purpose in the invention")
    specifications: Dict[str, Any] = Field(default_factory=dict, description="Technical specifications")


class ComputationalComplexity(BaseModel):
    """Computational complexity analysis."""
    time_complexity: str = Field(description="Big-O time complexity")
    space_complexity: str = Field(description="Big-O space complexity")
    paper_and_pencil_feasible: bool = Field(description="Can this be done with paper and pencil?")
    hardware_requirement_justification: str = Field(description="Why hardware is necessary")


class InventionProfile(BaseModel):
    """Structured profile of an invention."""
    # Basic Information
    title: str = Field(description="Title of the invention")
    technical_field: TechnicalField = Field(description="Primary technical field")
    inventors: List[str] = Field(default_factory=list, description="List of inventors")

    # Technical Details
    technical_problem: str = Field(description="Technical problem being solved")
    current_limitations: str = Field(description="Limitations of existing solutions")
    proposed_solution: str = Field(description="Proposed technical solution")
    key_innovations: List[str] = Field(description="Key innovative aspects")

    # Implementation
    implementation_details: str = Field(description="How the invention is implemented")
    hardware_components: List[HardwareComponent] = Field(default_factory=list)
    software_components: List[str] = Field(default_factory=list)
    algorithms: List[str] = Field(default_factory=list)

    # Computational Requirements
    computational_complexity: Optional[ComputationalComplexity] = None
    gpu_requirements: Optional[str] = None
    parallel_processing: Optional[str] = None

    # Alice Test Considerations
    abstract_idea_elements: List[str] = Field(default_factory=list)
    inventive_concept_elements: List[str] = Field(default_factory=list)
    technical_improvements: List[str] = Field(default_factory=list)

    # Additional Context
    use_cases: List[str] = Field(default_factory=list)
    advantages: List[str] = Field(default_factory=list)
    potential_embodiments: List[str] = Field(default_factory=list)

    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)


class PriorArt(BaseModel):
    """Prior art reference."""
    patent_number: Optional[str] = None
    publication_number: Optional[str] = None
    title: str
    abstract: str
    filing_date: Optional[str] = None
    publication_date: Optional[str] = None
    inventors: List[str] = Field(default_factory=list)
    assignee: Optional[str] = None
    claims: List[str] = Field(default_factory=list)
    similarity_score: float = Field(ge=0.0, le=1.0, description="Semantic similarity score")
    relevance_reason: str = Field(description="Why this prior art is relevant")
    key_differences: List[str] = Field(default_factory=list, description="Key differences from our invention")


class AliceTestResult(BaseModel):
    """Results of Alice Corp. v. CLS Bank analysis."""

    # Step 1: Abstract Idea Analysis
    contains_abstract_idea: bool
    abstract_idea_type: Optional[str] = None  # fundamental economic practice, mathematical concept, mental process
    abstract_idea_explanation: str

    # Step 2: Inventive Concept Analysis
    has_inventive_concept: bool
    inventive_concept_elements: List[str] = Field(default_factory=list)
    technical_improvements: List[str] = Field(default_factory=list)

    # Hardware Requirements
    hardware_limitations: List[str] = Field(default_factory=list)
    gpu_necessity_explanation: str
    non_generic_components: List[str] = Field(default_factory=list)

    # Overall Assessment
    alice_compliant: bool
    confidence_score: float = Field(ge=0.0, le=1.0)
    recommendations: List[str] = Field(default_factory=list)
    claim_amendments: List[str] = Field(default_factory=list)


class PatentClaim(BaseModel):
    """Individual patent claim."""
    claim_number: int
    claim_type: str  # "independent" or "dependent"
    depends_on: Optional[int] = None  # For dependent claims
    claim_text: str
    preamble: str
    transition: str  # "comprising", "consisting of", "consisting essentially of"
    body: str
    scope: str  # "broad", "medium", "narrow"


class PatentFigure(BaseModel):
    """Patent figure specification."""
    figure_number: int
    figure_type: str  # "block_diagram", "flowchart", "architecture", "graph", etc.
    title: str
    description: str
    file_path: Optional[str] = None
    elements: List[str] = Field(default_factory=list, description="Elements to label in figure")


class PatentSection(str, Enum):
    """Patent document sections."""
    TITLE = "title"
    ABSTRACT = "abstract"
    BACKGROUND = "background"
    SUMMARY = "summary"
    BRIEF_DESCRIPTION_OF_DRAWINGS = "brief_description_of_drawings"
    DETAILED_DESCRIPTION = "detailed_description"
    CLAIMS = "claims"
    EXAMPLES = "examples"


class PatentDraft(BaseModel):
    """Complete patent application draft."""
    # Metadata
    application_number: Optional[str] = None
    filing_date: Optional[datetime] = None
    draft_version: int = 1

    # Front Matter
    title: str
    abstract: str
    technical_field: str
    cross_reference: Optional[str] = None

    # Sections
    background: str
    summary: str
    brief_description_of_drawings: str
    detailed_description: str

    # Claims
    claims: List[PatentClaim] = Field(default_factory=list)

    # Figures
    figures: List[PatentFigure] = Field(default_factory=list)

    # Examples (optional but recommended)
    examples: Optional[str] = None

    # Supporting Data
    invention_profile: InventionProfile
    prior_art_references: List[PriorArt] = Field(default_factory=list)
    alice_test_result: Optional[AliceTestResult] = None

    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class ExaminerObjection(BaseModel):
    """USPTO Examiner objection or rejection."""
    objection_type: str  # "101", "102", "103", "112", "formal"
    section: PatentSection
    claim_numbers: List[int] = Field(default_factory=list)
    description: str
    legal_basis: str
    severity: str  # "critical", "substantial", "minor"
    suggested_amendment: Optional[str] = None


class ExaminationReport(BaseModel):
    """USPTO Examiner's report."""
    # Overall Assessment
    recommendation: str  # "allowance", "rejection", "objection"
    overall_comments: str

    # Section-by-Section Review
    objections: List[ExaminerObjection] = Field(default_factory=list)

    # Specific Issues
    alice_issues: List[str] = Field(default_factory=list)
    novelty_issues: List[str] = Field(default_factory=list)
    obviousness_issues: List[str] = Field(default_factory=list)
    enablement_issues: List[str] = Field(default_factory=list)
    clarity_issues: List[str] = Field(default_factory=list)

    # Prior Art Cited
    cited_prior_art: List[PriorArt] = Field(default_factory=list)

    # Required Actions
    required_amendments: List[str] = Field(default_factory=list)
    optional_improvements: List[str] = Field(default_factory=list)

    # Scores
    alice_compliance_score: float = Field(ge=0.0, le=100.0)
    novelty_score: float = Field(ge=0.0, le=100.0)
    clarity_score: float = Field(ge=0.0, le=100.0)
    overall_score: float = Field(ge=0.0, le=100.0)

    # Metadata
    examination_date: datetime = Field(default_factory=datetime.now)
    iteration_number: int = 1


class Amendment(BaseModel):
    """Patent application amendment."""
    amendment_number: int
    section: PatentSection
    original_text: str
    amended_text: str
    justification: str
    addresses_objection: Optional[str] = None


class FilingPackage(BaseModel):
    """Complete filing package."""
    patent_draft: PatentDraft
    examination_reports: List[ExaminationReport] = Field(default_factory=list)
    amendments: List[Amendment] = Field(default_factory=list)
    final_status: str  # "ready_for_filing", "needs_revision", "approved_by_examiner"

    # Export paths
    markdown_path: Optional[str] = None
    latex_path: Optional[str] = None
    word_path: Optional[str] = None

    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
