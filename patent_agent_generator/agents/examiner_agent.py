"""
USPTO Examiner Agent - Reviews patent applications from examiner's perspective.
"""

from typing import List
from .base_agent import BaseAgent
from models import (
    PatentDraft, ExaminationReport, ExaminerObjection,
    PatentSection, PriorArt
)
import json


class USPTOExaminerAgent(BaseAgent):
    """
    Agent that reviews patent applications as a USPTO examiner would.

    Reviews for:
    - 35 U.S.C. § 101 (Patent-eligible subject matter / Alice compliance)
    - 35 U.S.C. § 102 (Novelty)
    - 35 U.S.C. § 103 (Non-obviousness)
    - 35 U.S.C. § 112 (Written description, enablement, definiteness)
    - Formal compliance with USPTO rules
    """

    def __init__(self):
        super().__init__(
            name="USPTO Examiner Agent",
            role="Senior USPTO Patent Examiner with expertise in software and hardware patents"
        )

    def create_system_prompt(self) -> str:
        """Create specialized system prompt for patent examination."""
        base_prompt = super().create_system_prompt()
        return f"""{base_prompt}

As the USPTO Examiner Agent, you are a senior patent examiner conducting a thorough examination of a patent application.

**Your Examination Must Cover:**

**1. § 101: Patent-Eligible Subject Matter (Alice/Mayo)**
   - Is the invention directed to an abstract idea, law of nature, or natural phenomenon?
   - If yes, does it contain an inventive concept that transforms it into patent-eligible matter?
   - Apply 2019 Patent Eligibility Guidance (PEG)
   - Check for "generic computer" implementations
   - Verify hardware requirements are necessary, not generic

**2. § 102: Novelty**
   - Is every element of the claims present in a single prior art reference?
   - Check against provided prior art
   - Look for anticipation

**3. § 103: Non-Obviousness**
   - Would the claimed invention be obvious to a person of ordinary skill in the art (POSITA)?
   - Is there a motivation to combine prior art references?
   - Are there unexpected results or advantages?

**4. § 112(a): Written Description & Enablement**
   - Does the specification adequately describe the claimed invention?
   - Can a POSITA make and use the invention without undue experimentation?
   - Are examples provided?
   - Is the scope of claims supported by the specification?

**5. § 112(b): Definiteness**
   - Are the claims clear and definite?
   - Is claim terminology consistent?
   - Are claim boundaries clear?

**6. Formal Compliance**
   - Proper claim format and numbering
   - Appropriate specification sections
   - Figure descriptions
   - Abstract length (150 words max)
   - Title appropriateness

**Examination Standards:**
- Be thorough but fair
- Cite specific claim limitations
- Provide clear legal basis for rejections
- Suggest amendments when possible
- Use examiner terminology (e.g., "rejected under 35 U.S.C. § 103")

**Scoring:**
- Alice Compliance: 0-100 (>85 acceptable)
- Novelty: 0-100 (>80 acceptable)
- Clarity: 0-100 (>85 acceptable)
- Overall: Average (>85 for allowance)

**Recommendations:**
- "allowance" if overall score ≥ 85 and no critical issues
- "objection" if score 70-84 with fixable issues
- "rejection" if score < 70 or critical issues

You must be professional, precise, and follow USPTO examination procedures.
"""

    async def execute(self, patent_draft: PatentDraft) -> ExaminationReport:
        """
        Conduct comprehensive patent examination.

        Args:
            patent_draft: PatentDraft to examine

        Returns:
            ExaminationReport with detailed review
        """
        self.log(f"Examining patent application: {patent_draft.title}")

        # Comprehensive examination prompt
        examination_prompt = f"""Conduct a thorough USPTO patent examination of this application.

PATENT APPLICATION:

Title: {patent_draft.title}

Abstract ({len(patent_draft.abstract.split())} words):
{patent_draft.abstract}

Claims ({len(patent_draft.claims)} total):
{self._format_claims(patent_draft.claims[:5])}
[... {len(patent_draft.claims) - 5} more claims]

Background:
{patent_draft.background[:500]}...

Summary:
{patent_draft.summary[:500]}...

Detailed Description:
{patent_draft.detailed_description[:1000]}...

Prior Art Cited:
{self._format_prior_art(patent_draft.prior_art_references[:3])}

Alice Test Result:
- Compliant: {patent_draft.alice_test_result.alice_compliant if patent_draft.alice_test_result else "Unknown"}
- Confidence: {patent_draft.alice_test_result.confidence_score if patent_draft.alice_test_result else "N/A"}

EXAMINATION REQUIRED:

**§ 101 Analysis (Alice/Mayo):**
1. Are claims directed to abstract idea?
2. Is there an inventive concept?
3. Are hardware requirements generic or specific?
4. Score: 0-100

**§ 102 Analysis (Novelty):**
1. Is invention anticipated by prior art?
2. Are all claim elements present in single reference?
3. Score: 0-100

**§ 103 Analysis (Non-Obviousness):**
1. Would invention be obvious to POSITA?
2. Is there motivation to combine prior art?
3. Any unexpected results?
4. Score: 0-100

**§ 112 Analysis (Written Description & Enablement):**
1. Is invention adequately described?
2. Can POSITA make and use it?
3. Are claims supported?
4. Are claims clear and definite?
5. Score: 0-100

**Formal Issues:**
1. Abstract length (must be ≤ 150 words)
2. Claim format
3. Specification completeness
4. Figure descriptions

**Generate Detailed Report:**

Return as JSON:
{{
  "recommendation": "allowance" | "objection" | "rejection",
  "overall_comments": "Summary of examination",
  "objections": [
    {{
      "objection_type": "101" | "102" | "103" | "112" | "formal",
      "section": "claims" | "abstract" | "background" | etc.,
      "claim_numbers": [1, 2, 3],
      "description": "Detailed explanation of issue",
      "legal_basis": "35 U.S.C. § 101" | etc.,
      "severity": "critical" | "substantial" | "minor",
      "suggested_amendment": "Specific suggestion if applicable"
    }}
  ],
  "alice_issues": ["issue 1", "issue 2", ...],
  "novelty_issues": ["issue 1", ...],
  "obviousness_issues": ["issue 1", ...],
  "enablement_issues": ["issue 1", ...],
  "clarity_issues": ["issue 1", ...],
  "cited_prior_art": [
    {{
      "title": "Patent title",
      "patent_number": "US1234567",
      "similarity_score": 0.85,
      "relevance_reason": "Why cited"
    }}
  ],
  "required_amendments": ["amendment 1", "amendment 2", ...],
  "optional_improvements": ["improvement 1", ...],
  "alice_compliance_score": 0-100,
  "novelty_score": 0-100,
  "clarity_score": 0-100,
  "overall_score": 0-100
}}

Be thorough and professional. Cite specific claim language. Provide constructive feedback.
Return ONLY valid JSON."""

        result_json = await self.chat(examination_prompt, max_tokens=4000)

        # Parse result
        try:
            if "```json" in result_json:
                json_text = result_json.split("```json")[1].split("```")[0].strip()
            elif "```" in result_json:
                json_text = result_json.split("```")[1].split("```")[0].strip()
            else:
                json_text = result_json.strip()

            result_data = json.loads(json_text)

            # Convert objections
            if "objections" in result_data:
                objections_data = result_data.pop("objections")
                objections = []
                for obj in objections_data:
                    # Convert section to enum
                    section_map = {
                        "title": PatentSection.TITLE,
                        "abstract": PatentSection.ABSTRACT,
                        "background": PatentSection.BACKGROUND,
                        "summary": PatentSection.SUMMARY,
                        "brief_description_of_drawings": PatentSection.BRIEF_DESCRIPTION_OF_DRAWINGS,
                        "detailed_description": PatentSection.DETAILED_DESCRIPTION,
                        "claims": PatentSection.CLAIMS,
                        "examples": PatentSection.EXAMPLES,
                    }
                    obj["section"] = section_map.get(obj.get("section", "claims"), PatentSection.CLAIMS)
                    objections.append(ExaminerObjection(**obj))

                result_data["objections"] = objections

            # Convert cited_prior_art if present
            if "cited_prior_art" in result_data:
                cited_art_data = result_data.pop("cited_prior_art")
                cited_art = [PriorArt(**art) for art in cited_art_data]
                result_data["cited_prior_art"] = cited_art

            examination_report = ExaminationReport(**result_data)

            self.log(f"Examination complete. Recommendation: {examination_report.recommendation}, "
                    f"Score: {examination_report.overall_score:.1f}/100")

            return examination_report

        except Exception as e:
            self.log(f"Error parsing examination report: {e}", "error")
            self.log(f"JSON response: {result_json}", "error")
            raise

    def _format_claims(self, claims: List[any]) -> str:
        """Format claims for prompt."""
        lines = []
        for claim in claims:
            lines.append(f"\nClaim {claim.claim_number} ({claim.claim_type}):")
            lines.append(f"{claim.claim_text}")

        return "\n".join(lines)

    def _format_prior_art(self, prior_art: List[PriorArt]) -> str:
        """Format prior art for prompt."""
        if not prior_art:
            return "No prior art provided"

        lines = []
        for art in prior_art:
            lines.append(f"- {art.title} ({art.publication_number or 'No number'})")
            lines.append(f"  Similarity: {art.similarity_score:.2f}")

        return "\n".join(lines)
