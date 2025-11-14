"""
Patent Writer Agent - Generates professional USPTO-compliant patent applications.
"""

from typing import List, Optional
from .base_agent import BaseAgent
from models import (
    InventionProfile, PatentDraft, PatentClaim, PatentFigure,
    PriorArt, AliceTestResult
)
import json


class PatentWriterAgent(BaseAgent):
    """Agent that generates complete patent application drafts."""

    def __init__(self):
        super().__init__(
            name="Patent Writer Agent",
            role="Expert patent attorney specializing in USPTO patent application drafting"
        )

    def create_system_prompt(self) -> str:
        """Create specialized system prompt for patent writing."""
        base_prompt = super().create_system_prompt()
        return f"""{base_prompt}

As the Patent Writer Agent, you are an expert patent attorney who drafts professional, USPTO-compliant patent applications.

**Key Requirements:**

1. **Follow USPTO MPEP Guidelines**
   - 37 CFR 1.71-1.77 (Application format)
   - MPEP 608.01 (Specification requirements)
   - MPEP 2100 (Patentability)

2. **Section Structure (in order):**
   - Title of the Invention
   - Cross-Reference to Related Applications (if any)
   - Statement Regarding Federally Sponsored Research (if any)
   - Background of the Invention
   - Brief Summary of the Invention
   - Brief Description of the Drawings
   - Detailed Description of the Invention
   - Claims
   - Abstract

3. **Writing Style:**
   - Present tense for descriptions
   - Clear, precise technical language
   - Avoid ambiguous terms ("approximately", "substantially" only when necessary)
   - Use consistent terminology throughout
   - Define technical terms on first use

4. **Claims Requirements:**
   - Independent claims: Broad but supported
   - Dependent claims: Add specific limitations
   - Use proper claim format: preamble + transition + body
   - Transitions: "comprising" (open-ended), "consisting of" (closed), "consisting essentially of" (middle)
   - Number claims sequentially
   - Claim 1 should be broadest independent claim

5. **Alice Compliance:**
   - Emphasize hardware requirements (GPU, specialized processors)
   - Demonstrate technical improvements with metrics
   - Show inventive concept beyond abstract idea
   - Avoid "generic computer" language
   - Highlight non-conventional elements

6. **Prior Art Differentiation:**
   - Distinguish from prior art explicitly
   - Highlight novel combinations
   - Emphasize unexpected results/advantages

7. **Enablement (35 U.S.C. § 112):**
   - Provide sufficient detail for person skilled in art to make and use
   - Include working examples
   - Describe alternative embodiments
   - Explain technical principles

You must produce high-quality, professional patent applications that would satisfy USPTO examiners.
"""

    async def execute(
        self,
        invention: InventionProfile,
        prior_art: List[PriorArt],
        alice_result: AliceTestResult
    ) -> PatentDraft:
        """
        Generate complete patent application draft.

        Args:
            invention: InventionProfile
            prior_art: List of prior art references
            alice_result: Alice test analysis results

        Returns:
            Complete PatentDraft
        """
        self.log(f"Generating patent application for: {invention.title}")

        # Generate each section
        title = await self._generate_title(invention)
        abstract = await self._generate_abstract(invention)
        background = await self._generate_background(invention, prior_art)
        summary = await self._generate_summary(invention, alice_result)
        detailed_description = await self._generate_detailed_description(invention, alice_result)
        claims = await self._generate_claims(invention, alice_result)
        figures_spec = await self._generate_figures_specification(invention)

        # Create brief description of drawings
        brief_drawings = self._create_brief_description_of_drawings(figures_spec)

        # Create examples section
        examples = await self._generate_examples(invention)

        # Assemble patent draft
        patent_draft = PatentDraft(
            title=title,
            abstract=abstract,
            technical_field=invention.technical_field.value,
            background=background,
            summary=summary,
            brief_description_of_drawings=brief_drawings,
            detailed_description=detailed_description,
            claims=claims,
            figures=figures_spec,
            examples=examples,
            invention_profile=invention,
            prior_art_references=prior_art,
            alice_test_result=alice_result
        )

        self.log(f"Patent draft generated: {len(claims)} claims, {len(figures_spec)} figures")
        return patent_draft

    async def _generate_title(self, invention: InventionProfile) -> str:
        """Generate patent title (500 characters max)."""
        prompt = f"""Generate a concise, descriptive patent title for this invention.

Invention: {invention.title}
Technical Field: {invention.technical_field.value}
Key Innovation: {invention.key_innovations[0] if invention.key_innovations else invention.proposed_solution[:100]}

Requirements:
- Maximum 500 characters (typically 50-150 characters)
- Describe the invention, not abstract idea
- Use technical terms
- Be specific but not overly narrow
- Follow USPTO format

Examples of good titles:
- "GPU-Accelerated Neural Network Training System with Dynamic Memory Allocation"
- "Quantum-Resistant Cryptographic System Using Lattice-Based Algorithms"
- "Real-Time Video Processing System with Hardware-Accelerated Object Detection"

Return ONLY the title, nothing else."""

        title = await self.chat(prompt)
        return title.strip().strip('"\'')

    async def _generate_abstract(self, invention: InventionProfile) -> str:
        """Generate abstract (150 words max)."""
        prompt = f"""Write a patent abstract for this invention.

Invention: {invention.title}
Problem: {invention.technical_problem}
Solution: {invention.proposed_solution}
Key Innovations: {', '.join(invention.key_innovations[:3])}
Hardware: {', '.join([c.name for c in invention.hardware_components[:3]])}

Requirements:
- Maximum 150 words
- Single paragraph
- Present tense
- Concise summary of invention
- Include: what it is, what it does, key advantages
- Mention hardware if relevant
- No references to claims or figures

Return ONLY the abstract text."""

        abstract = await self.chat(prompt)
        return abstract.strip()

    async def _generate_background(
        self,
        invention: InventionProfile,
        prior_art: List[PriorArt]
    ) -> str:
        """Generate Background of the Invention section."""
        prompt = f"""Write the "Background of the Invention" section for this patent application.

FIELD OF THE INVENTION:
{invention.technical_field.value}

TECHNICAL PROBLEM:
{invention.technical_problem}

CURRENT LIMITATIONS:
{invention.current_limitations}

PRIOR ART (top 3):
{self._format_prior_art(prior_art[:3])}

REQUIREMENTS:
1. Start with "Field of the Invention" subsection (1 paragraph)
2. Follow with "Description of Related Art" subsection
3. Describe the technical field and problem
4. Explain limitations of existing solutions
5. Do NOT disparage prior art
6. Do NOT describe our solution (that's for Summary)
7. Set up the need for our invention
8. Use present tense
9. Be objective and technical

Format:
## Field of the Invention

[paragraph describing the technical field]

## Description of Related Art

[paragraphs describing existing solutions and their limitations]

Return the complete Background section."""

        background = await self.chat(prompt)
        return background.strip()

    async def _generate_summary(
        self,
        invention: InventionProfile,
        alice_result: AliceTestResult
    ) -> str:
        """Generate Summary of the Invention section."""
        prompt = f"""Write the "Summary of the Invention" section for this patent application.

INVENTION:
Title: {invention.title}
Problem: {invention.technical_problem}
Solution: {invention.proposed_solution}

KEY INNOVATIONS:
{self._format_list(invention.key_innovations)}

TECHNICAL IMPROVEMENTS:
{self._format_list(invention.technical_improvements)}

HARDWARE COMPONENTS:
{self._format_list([f"{c.name} ({c.type}): {c.purpose}" for c in invention.hardware_components])}

ALICE COMPLIANCE ELEMENTS:
Inventive Concepts: {', '.join(alice_result.inventive_concept_elements[:3])}
GPU Necessity: {alice_result.gpu_necessity_explanation[:200]}

REQUIREMENTS:
1. Summarize the invention in 2-4 paragraphs
2. Explain what the invention is and how it works (high level)
3. Highlight key advantages and technical improvements
4. Emphasize hardware requirements for Alice compliance
5. Mention specific technical improvements with benefits
6. State advantages over prior art
7. Use present tense
8. Be clear but not overly detailed (details go in Detailed Description)

Format should be professional USPTO style.

Return the complete Summary section."""

        summary = await self.chat(prompt)
        return summary.strip()

    async def _generate_detailed_description(
        self,
        invention: InventionProfile,
        alice_result: AliceTestResult
    ) -> str:
        """Generate Detailed Description section."""
        prompt = f"""Write the "Detailed Description of the Invention" section for this patent application.

INVENTION PROFILE:
Title: {invention.title}
Technical Field: {invention.technical_field.value}

Technical Problem: {invention.technical_problem}
Proposed Solution: {invention.proposed_solution}

Implementation Details:
{invention.implementation_details}

Hardware Components:
{self._format_list([f"{c.name} ({c.type}): {c.purpose}" for c in invention.hardware_components])}

Software Components:
{self._format_list(invention.software_components)}

Algorithms:
{self._format_list(invention.algorithms)}

Computational Complexity:
{self._format_complexity(invention.computational_complexity)}

GPU Requirements: {invention.gpu_requirements or "N/A"}
Parallel Processing: {invention.parallel_processing or "N/A"}

Technical Improvements:
{self._format_list(invention.technical_improvements)}

Use Cases:
{self._format_list(invention.use_cases)}

Advantages:
{self._format_list(invention.advantages)}

Potential Embodiments:
{self._format_list(invention.potential_embodiments)}

ALICE COMPLIANCE:
{self._format_list(alice_result.inventive_concept_elements)}

REQUIREMENTS:
1. Provide detailed, enabling description
2. Reference figures (e.g., "FIG. 1", "FIG. 2")
3. Use consistent terminology matching claims
4. Describe structure and function
5. Explain how components interact
6. Provide specific technical details
7. Include numerical examples/ranges where applicable
8. Describe alternative embodiments
9. Explain why hardware (GPU, etc.) is necessary
10. Detail computational complexity to show non-abstract nature
11. Use clear section headers
12. Ensure person skilled in art could make and use the invention

Structure suggestion:
- Overview
- System Architecture (reference FIG. 1)
- Hardware Components
- Software Components
- Method of Operation (reference FIG. 2)
- Computational Details
- Alternative Embodiments
- Advantages and Technical Improvements

Return complete Detailed Description with proper formatting."""

        detailed = await self.chat(prompt, max_tokens=4000)
        return detailed.strip()

    async def _generate_claims(
        self,
        invention: InventionProfile,
        alice_result: AliceTestResult
    ) -> List[PatentClaim]:
        """Generate patent claims."""
        prompt = f"""Generate comprehensive patent claims for this invention.

INVENTION:
{invention.title}

SOLUTION:
{invention.proposed_solution}

KEY INNOVATIONS:
{self._format_list(invention.key_innovations)}

HARDWARE (Critical for Alice compliance):
{self._format_list([f"{c.name} ({c.type})" for c in invention.hardware_components])}

TECHNICAL IMPROVEMENTS:
{self._format_list(invention.technical_improvements)}

ALICE COMPLIANCE REQUIREMENTS:
{self._format_list(alice_result.inventive_concept_elements)}

CLAIM STRUCTURE REQUIRED:
Generate 15-20 claims including:
1. Claim 1: Broadest independent system claim (emphasize hardware)
2. Claims 2-5: Dependent claims adding specific hardware features
3. Claim 6: Independent method claim
4. Claims 7-12: Dependent claims adding specific method steps
5. Claim 13: Independent apparatus claim (alternative perspective)
6. Claims 14-20: Dependent claims for specific embodiments

CLAIM FORMAT:
{{
  "claim_number": 1,
  "claim_type": "independent",
  "depends_on": null,
  "claim_text": "Full claim text...",
  "preamble": "A system for...",
  "transition": "comprising",
  "body": "detailed elements",
  "scope": "broad"
}}

REQUIREMENTS:
- Use "comprising" for open-ended claims
- Include specific hardware (GPU, processor types)
- Emphasize inventive concept
- Avoid "generic computer" language
- Show technical improvements
- Make independent claims broad but enabled
- Make dependent claims progressively narrower
- Use consistent terminology
- Number sequentially 1, 2, 3...

Return as JSON array of claim objects.
Return ONLY valid JSON."""

        claims_json = await self.chat(prompt, max_tokens=4000)

        # Parse claims
        try:
            if "```json" in claims_json:
                json_text = claims_json.split("```json")[1].split("```")[0].strip()
            elif "```" in claims_json:
                json_text = claims_json.split("```")[1].split("```")[0].strip()
            else:
                json_text = claims_json.strip()

            claims_data = json.loads(json_text)
            claims = [PatentClaim(**claim) for claim in claims_data]

            return claims

        except Exception as e:
            self.log(f"Error parsing claims: {e}", "error")
            # Return minimal fallback claim
            return [PatentClaim(
                claim_number=1,
                claim_type="independent",
                claim_text=f"A system for {invention.title.lower()}.",
                preamble=f"A system for {invention.title.lower()}",
                transition="comprising",
                body="components as described",
                scope="broad"
            )]

    async def _generate_figures_specification(
        self,
        invention: InventionProfile
    ) -> List[PatentFigure]:
        """Generate figure specifications."""
        prompt = f"""Specify patent figures needed for this invention.

INVENTION:
{invention.title}

SOLUTION:
{invention.proposed_solution}

HARDWARE:
{self._format_list([f"{c.name} ({c.type})" for c in invention.hardware_components])}

IMPLEMENTATION:
{invention.implementation_details[:500]}

TYPICAL PATENT FIGURES:
1. System architecture / block diagram
2. Method flowchart
3. Hardware component diagram
4. Data flow diagram
5. Detailed component diagrams
6. Performance comparison graphs

Specify 4-6 figures for this patent:

Return as JSON array:
[
  {{
    "figure_number": 1,
    "figure_type": "block_diagram",
    "title": "System Architecture",
    "description": "Block diagram showing overall system architecture",
    "elements": ["GPU", "CPU", "Memory", "Controller", etc.]
  }},
  ...
]

Return ONLY valid JSON."""

        figures_json = await self.chat(prompt)

        try:
            if "```json" in figures_json:
                json_text = figures_json.split("```json")[1].split("```")[0].strip()
            else:
                json_text = figures_json.strip()

            figures_data = json.loads(json_text)
            figures = [PatentFigure(**fig) for fig in figures_data]

            return figures

        except Exception as e:
            self.log(f"Error parsing figures: {e}", "error")
            return []

    def _create_brief_description_of_drawings(
        self,
        figures: List[PatentFigure]
    ) -> str:
        """Create Brief Description of Drawings section."""
        if not figures:
            return "No drawings provided."

        lines = ["## Brief Description of the Drawings\n"]

        for fig in figures:
            lines.append(f"FIG. {fig.figure_number} is a {fig.figure_type.replace('_', ' ')} "
                        f"showing {fig.description}.\n")

        return "\n".join(lines)

    async def _generate_examples(self, invention: InventionProfile) -> str:
        """Generate Examples section."""
        prompt = f"""Write an "Examples" section for this patent application.

INVENTION:
{invention.title}

USE CASES:
{self._format_list(invention.use_cases)}

TECHNICAL IMPROVEMENTS:
{self._format_list(invention.technical_improvements)}

REQUIREMENTS:
- Provide 1-2 concrete working examples
- Include specific numerical values/parameters
- Show technical improvements with metrics
- Demonstrate enablement
- Use "Example 1", "Example 2" format
- Be specific and detailed

Return the Examples section."""

        examples = await self.chat(prompt)
        return examples.strip()

    def _format_list(self, items: List[str]) -> str:
        """Format list for prompt."""
        if not items:
            return "None"
        return "\n".join(f"- {item}" for item in items)

    def _format_prior_art(self, prior_art: List[PriorArt]) -> str:
        """Format prior art for prompt."""
        if not prior_art:
            return "No prior art provided"

        lines = []
        for art in prior_art:
            lines.append(f"- {art.title}")
            lines.append(f"  {art.abstract[:200]}...")
            if art.key_differences:
                lines.append(f"  Differences: {', '.join(art.key_differences[:2])}")

        return "\n".join(lines)

    def _format_complexity(self, complexity: Optional[Any]) -> str:
        """Format computational complexity."""
        if not complexity:
            return "Not specified"

        return f"""- Time: {complexity.time_complexity}
- Space: {complexity.space_complexity}
- Paper & Pencil: {complexity.paper_and_pencil_feasible}
- Justification: {complexity.hardware_requirement_justification}
"""
