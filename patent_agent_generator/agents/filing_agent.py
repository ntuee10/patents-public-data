"""
Filing Agent - Iteratively improves patent application based on examiner feedback.
"""

from typing import List, Tuple
from .base_agent import BaseAgent
from models import (
    PatentDraft, ExaminationReport, Amendment,
    PatentSection, PatentClaim
)
import json


class FilingAgent(BaseAgent):
    """
    Agent that revises patent applications based on examiner feedback.

    Iteratively improves the application until it meets examiner's requirements.
    """

    def __init__(self):
        super().__init__(
            name="Filing Agent",
            role="Expert patent prosecution attorney specializing in USPTO responses"
        )

    def create_system_prompt(self) -> str:
        """Create specialized system prompt for filing agent."""
        base_prompt = super().create_system_prompt()
        return f"""{base_prompt}

As the Filing Agent, you are an expert patent attorney who responds to USPTO office actions and examiner feedback.

**Your Responsibilities:**

1. **Analyze Examiner Objections:**
   - Understand the legal basis for each objection
   - Identify what needs to be fixed
   - Prioritize critical vs. minor issues

2. **Generate Amendments:**
   - Revise claims to overcome rejections
   - Strengthen Alice compliance language
   - Add missing limitations
   - Clarify ambiguous terms
   - Maintain claim scope where possible

3. **Revise Specification:**
   - Add supporting disclosure for amended claims
   - Strengthen technical descriptions
   - Add examples if needed
   - Clarify enablement

4. **Response Strategy:**
   - Address all examiner objections
   - Provide claim amendments
   - Update specification sections
   - Maintain patent scope
   - Use persuasive arguments

5. **Quality Standards:**
   - Amendments must overcome objections
   - Claims must remain broad yet enabled
   - Specification must support claims
   - All changes must be consistent

**Amendment Format:**
- Quote original text
- Provide amended text
- Explain justification
- Reference examiner's objection

You must be strategic, thorough, and persuasive while maintaining technical accuracy.
"""

    async def execute(
        self,
        patent_draft: PatentDraft,
        examination_report: ExaminationReport
    ) -> Tuple[PatentDraft, List[Amendment]]:
        """
        Revise patent application based on examination report.

        Args:
            patent_draft: Current PatentDraft
            examination_report: ExaminationReport with objections

        Returns:
            Tuple of (revised PatentDraft, list of Amendments)
        """
        self.log(f"Processing examination report: {examination_report.recommendation}")
        self.log(f"Found {len(examination_report.objections)} objections")

        amendments = []

        # Process each objection type
        if examination_report.alice_issues:
            alice_amendments = await self._address_alice_issues(
                patent_draft,
                examination_report
            )
            amendments.extend(alice_amendments)

        if examination_report.novelty_issues or examination_report.obviousness_issues:
            art_amendments = await self._address_prior_art_issues(
                patent_draft,
                examination_report
            )
            amendments.extend(art_amendments)

        if examination_report.enablement_issues:
            enablement_amendments = await self._address_enablement_issues(
                patent_draft,
                examination_report
            )
            amendments.extend(enablement_amendments)

        if examination_report.clarity_issues:
            clarity_amendments = await self._address_clarity_issues(
                patent_draft,
                examination_report
            )
            amendments.extend(clarity_amendments)

        # Apply amendments to create revised draft
        revised_draft = await self._apply_amendments(patent_draft, amendments)

        self.log(f"Generated {len(amendments)} amendments")

        return revised_draft, amendments

    async def _address_alice_issues(
        self,
        patent_draft: PatentDraft,
        examination_report: ExaminationReport
    ) -> List[Amendment]:
        """Address Alice/§ 101 issues."""
        self.log("Addressing Alice compliance issues")

        prompt = f"""Generate amendments to overcome these Alice/§ 101 objections:

CURRENT CLAIMS (first 3):
{self._format_claims(patent_draft.claims[:3])}

ALICE ISSUES:
{self._format_list(examination_report.alice_issues)}

EXAMINER OBJECTIONS:
{self._format_objections([obj for obj in examination_report.objections if obj.objection_type == "101"])}

REQUIRED AMENDMENTS:
{self._format_list(examination_report.required_amendments)}

CURRENT ALICE RESULT:
{self._format_alice_result(patent_draft.alice_test_result)}

TASK:
Generate claim amendments that:
1. Add specific hardware limitations (GPU type, configuration)
2. Emphasize technical improvements with metrics
3. Show inventive concept beyond abstract idea
4. Remove "generic computer" language
5. Add specific implementation details
6. Demonstrate why hardware is necessary

Return as JSON array of amendments:
[
  {{
    "amendment_number": 1,
    "section": "claims",
    "original_text": "Original claim 1 text...",
    "amended_text": "Amended claim 1 text...",
    "justification": "Addresses Alice objection by adding GPU limitations and technical improvements",
    "addresses_objection": "101 - abstract idea rejection"
  }},
  ...
]

Focus on claims that were objected to.
Return ONLY valid JSON."""

        amendments_json = await self.chat(prompt, max_tokens=3000)

        return self._parse_amendments(amendments_json)

    async def _address_prior_art_issues(
        self,
        patent_draft: PatentDraft,
        examination_report: ExaminationReport
    ) -> List[Amendment]:
        """Address novelty/obviousness issues."""
        self.log("Addressing prior art issues")

        prompt = f"""Generate amendments to overcome prior art rejections:

CURRENT CLAIMS (first 3):
{self._format_claims(patent_draft.claims[:3])}

CITED PRIOR ART:
{self._format_prior_art(examination_report.cited_prior_art)}

NOVELTY ISSUES:
{self._format_list(examination_report.novelty_issues)}

OBVIOUSNESS ISSUES:
{self._format_list(examination_report.obviousness_issues)}

KEY DIFFERENCES FROM PRIOR ART:
{self._format_list([d for ref in patent_draft.prior_art_references for d in ref.key_differences[:2]])}

TASK:
Generate amendments that:
1. Add limitations not present in prior art
2. Emphasize novel combinations
3. Highlight unexpected results
4. Add specific implementation details that differ from prior art
5. Incorporate dependent claim limitations if helpful

Return as JSON array of amendments (same format as before).
Return ONLY valid JSON."""

        amendments_json = await self.chat(prompt, max_tokens=3000)

        return self._parse_amendments(amendments_json)

    async def _address_enablement_issues(
        self,
        patent_draft: PatentDraft,
        examination_report: ExaminationReport
    ) -> List[Amendment]:
        """Address § 112 enablement issues."""
        self.log("Addressing enablement issues")

        prompt = f"""Generate specification amendments to address enablement issues:

ENABLEMENT ISSUES:
{self._format_list(examination_report.enablement_issues)}

CURRENT DETAILED DESCRIPTION:
{patent_draft.detailed_description[:1000]}...

CURRENT EXAMPLES:
{patent_draft.examples[:500] if patent_draft.examples else "None provided"}

TASK:
Generate amendments that:
1. Add missing technical details
2. Provide working examples
3. Explain how to make and use the invention
4. Add parameter ranges/values
5. Describe alternative embodiments

Focus on Detailed Description and Examples sections.

Return as JSON array of amendments.
Return ONLY valid JSON."""

        amendments_json = await self.chat(prompt, max_tokens=2000)

        return self._parse_amendments(amendments_json)

    async def _address_clarity_issues(
        self,
        patent_draft: PatentDraft,
        examination_report: ExaminationReport
    ) -> List[Amendment]:
        """Address claim clarity issues."""
        self.log("Addressing clarity issues")

        prompt = f"""Generate amendments to improve claim clarity:

CLARITY ISSUES:
{self._format_list(examination_report.clarity_issues)}

OBJECTIONS:
{self._format_objections([obj for obj in examination_report.objections if obj.objection_type == "112"])}

TASK:
Generate amendments that:
1. Clarify ambiguous terms
2. Fix inconsistent terminology
3. Improve claim definiteness
4. Add antecedent basis where missing
5. Correct grammatical issues

Return as JSON array of amendments.
Return ONLY valid JSON."""

        amendments_json = await self.chat(prompt, max_tokens=2000)

        return self._parse_amendments(amendments_json)

    async def _apply_amendments(
        self,
        patent_draft: PatentDraft,
        amendments: List[Amendment]
    ) -> PatentDraft:
        """Apply amendments to create revised patent draft."""
        self.log("Applying amendments to patent draft")

        # Create a copy of the patent draft
        revised_draft = patent_draft.model_copy(deep=True)
        revised_draft.draft_version += 1

        # Group amendments by section
        amendments_by_section = {}
        for amendment in amendments:
            section = amendment.section
            if section not in amendments_by_section:
                amendments_by_section[section] = []
            amendments_by_section[section].append(amendment)

        # Apply amendments to each section
        for section, section_amendments in amendments_by_section.items():
            if section == PatentSection.CLAIMS:
                revised_draft.claims = await self._apply_claim_amendments(
                    revised_draft.claims,
                    section_amendments
                )
            elif section == PatentSection.ABSTRACT:
                for amendment in section_amendments:
                    revised_draft.abstract = amendment.amended_text
            elif section == PatentSection.BACKGROUND:
                for amendment in section_amendments:
                    revised_draft.background = revised_draft.background.replace(
                        amendment.original_text,
                        amendment.amended_text
                    )
            elif section == PatentSection.SUMMARY:
                for amendment in section_amendments:
                    revised_draft.summary = revised_draft.summary.replace(
                        amendment.original_text,
                        amendment.amended_text
                    )
            elif section == PatentSection.DETAILED_DESCRIPTION:
                for amendment in section_amendments:
                    revised_draft.detailed_description = revised_draft.detailed_description.replace(
                        amendment.original_text,
                        amendment.amended_text
                    )

        return revised_draft

    async def _apply_claim_amendments(
        self,
        claims: List[PatentClaim],
        amendments: List[Amendment]
    ) -> List[PatentClaim]:
        """Apply amendments to claims."""
        revised_claims = [claim.model_copy() for claim in claims]

        for amendment in amendments:
            # Find claim to amend (extract claim number from original text)
            for claim in revised_claims:
                if amendment.original_text in claim.claim_text:
                    claim.claim_text = amendment.amended_text
                    break

        return revised_claims

    def _parse_amendments(self, amendments_json: str) -> List[Amendment]:
        """Parse amendments from JSON response."""
        try:
            if "```json" in amendments_json:
                json_text = amendments_json.split("```json")[1].split("```")[0].strip()
            elif "```" in amendments_json:
                json_text = amendments_json.split("```")[1].split("```")[0].strip()
            else:
                json_text = amendments_json.strip()

            amendments_data = json.loads(json_text)

            amendments = []
            for i, amendment_dict in enumerate(amendments_data):
                # Convert section string to enum
                section_map = {
                    "claims": PatentSection.CLAIMS,
                    "abstract": PatentSection.ABSTRACT,
                    "background": PatentSection.BACKGROUND,
                    "summary": PatentSection.SUMMARY,
                    "detailed_description": PatentSection.DETAILED_DESCRIPTION,
                    "examples": PatentSection.EXAMPLES,
                }

                amendment_dict["section"] = section_map.get(
                    amendment_dict.get("section", "claims"),
                    PatentSection.CLAIMS
                )

                if "amendment_number" not in amendment_dict:
                    amendment_dict["amendment_number"] = i + 1

                amendments.append(Amendment(**amendment_dict))

            return amendments

        except Exception as e:
            self.log(f"Error parsing amendments: {e}", "error")
            return []

    def _format_claims(self, claims: List[PatentClaim]) -> str:
        """Format claims for prompt."""
        return "\n\n".join(
            f"Claim {claim.claim_number}: {claim.claim_text}"
            for claim in claims
        )

    def _format_list(self, items: List[str]) -> str:
        """Format list for prompt."""
        if not items:
            return "None"
        return "\n".join(f"- {item}" for item in items)

    def _format_objections(self, objections: List[any]) -> str:
        """Format objections for prompt."""
        if not objections:
            return "None"

        return "\n\n".join(
            f"Objection ({obj.objection_type}):\n"
            f"  Section: {obj.section.value}\n"
            f"  Claims: {obj.claim_numbers}\n"
            f"  Issue: {obj.description}\n"
            f"  Suggested: {obj.suggested_amendment or 'None'}"
            for obj in objections
        )

    def _format_prior_art(self, prior_art: List[any]) -> str:
        """Format prior art for prompt."""
        if not prior_art:
            return "None"

        return "\n".join(
            f"- {art.title} (similarity: {art.similarity_score:.2f})"
            for art in prior_art
        )

    def _format_alice_result(self, alice_result: any) -> str:
        """Format Alice result for prompt."""
        if not alice_result:
            return "Not available"

        return f"""- Contains Abstract Idea: {alice_result.contains_abstract_idea}
- Has Inventive Concept: {alice_result.has_inventive_concept}
- Alice Compliant: {alice_result.alice_compliant}
- Confidence: {alice_result.confidence_score:.2f}
"""
