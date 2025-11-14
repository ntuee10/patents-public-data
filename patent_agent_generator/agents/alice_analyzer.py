"""
Alice Test Analyzer - Ensures patent eligibility under Alice Corp. v. CLS Bank.
"""

from typing import List, Dict, Any
from .base_agent import BaseAgent
from models import InventionProfile, AliceTestResult
import json


class AliceTestAnalyzer(BaseAgent):
    """
    Agent that analyzes patent eligibility under Alice Corp. v. CLS Bank International.

    The Alice test has two steps:
    1. Is the claim directed to an abstract idea (law of nature, natural phenomenon,
       or abstract idea)?
    2. If yes, does the claim contain an "inventive concept" that transforms it into
       patent-eligible subject matter?
    """

    def __init__(self):
        super().__init__(
            name="Alice Test Analyzer",
            role="Expert in patent eligibility analysis under 35 U.S.C. § 101 and Alice/Mayo framework"
        )

    def create_system_prompt(self) -> str:
        """Create specialized system prompt for Alice analysis."""
        base_prompt = super().create_system_prompt()
        return f"""{base_prompt}

As the Alice Test Analyzer, you are an expert in the two-step Alice/Mayo framework:

**Step 1: Abstract Idea Analysis**
Determine if the claims are directed to:
- Abstract ideas (fundamental economic practices, mathematical concepts, mental processes)
- Laws of nature
- Natural phenomena

**Step 2: Inventive Concept Analysis**
If Step 1 is yes, determine if there is "significantly more" than the abstract idea:
- Improvements to computer/technology functionality (not just using generic computers)
- Non-conventional, unconventional steps
- Specific hardware requirements that are necessary, not generic
- Technical solutions to technical problems
- Particular machines or transformations

**Critical Considerations for Software/AI Patents:**

1. **Hardware Requirements Must Be Necessary, Not Generic**
   - ✓ GOOD: "GPU required because problem requires >10^12 operations, infeasible on CPU"
   - ✗ BAD: "Computer required to run the algorithm"

2. **Technical Improvements Must Be Specific**
   - ✓ GOOD: "Reduces latency from 100ms to 10ms via novel GPU memory management"
   - ✗ BAD: "Makes processing faster"

3. **Demonstrate Non-Paper-and-Pencil Nature**
   - Show computational complexity (e.g., O(n^3) with n=10^6)
   - Quantify data volumes (e.g., "processes 1TB of data in real-time")
   - Cite hardware specifications (e.g., "requires 40GB GPU memory")

4. **Avoid Generic Computer Implementation**
   - Don't claim "a computer that performs [abstract idea]"
   - Do claim "a specialized GPU-based system that overcomes [technical problem]"

**Recent Case Law Guidance:**
- Enfish v. Microsoft (2016): Technical improvement to computer functionality is not abstract
- McRO v. Bandai Namco (2016): Specific improvements using non-conventional, non-generic approach
- DDR Holdings v. Hotels.com (2014): Solution rooted in computer technology

Your analysis must be rigorous and based on current USPTO guidance (2019 PEG).
"""

    async def execute(self, invention: InventionProfile) -> AliceTestResult:
        """
        Perform Alice test analysis on invention.

        Args:
            invention: InventionProfile to analyze

        Returns:
            AliceTestResult with detailed analysis
        """
        self.log(f"Analyzing Alice compliance for: {invention.title}")

        # Create comprehensive analysis prompt
        analysis_prompt = f"""Perform a comprehensive Alice Corp. v. CLS Bank eligibility analysis for this invention.

INVENTION DETAILS:
Title: {invention.title}
Technical Field: {invention.technical_field.value}

Technical Problem: {invention.technical_problem}
Proposed Solution: {invention.proposed_solution}

Key Innovations:
{self._format_list(invention.key_innovations)}

Hardware Components:
{self._format_hardware(invention.hardware_components)}

Computational Complexity:
{self._format_complexity(invention.computational_complexity)}

GPU Requirements: {invention.gpu_requirements or "Not specified"}
Parallel Processing: {invention.parallel_processing or "Not specified"}

Technical Improvements:
{self._format_list(invention.technical_improvements)}

ANALYSIS REQUIRED:

**STEP 1: Abstract Idea Analysis**
1. Does this invention involve any abstract ideas?
2. If yes, what type? (fundamental economic practice / mathematical concept / mental process / method of organizing human activity)
3. Explain your reasoning with specific examples from the invention

**STEP 2: Inventive Concept Analysis**
1. Are there elements that amount to "significantly more" than the abstract idea?
2. Identify specific inventive concept elements:
   - Novel hardware configurations
   - Unconventional processing methods
   - Technical improvements to computer functionality
   - Specific solutions to technical problems
3. Why is specialized hardware (GPU, etc.) NECESSARY not just convenient?

**HARDWARE JUSTIFICATION**
Explain why the hardware requirements make this patent-eligible:
- Computational requirements that exceed conventional computing
- Why paper-and-pencil is infeasible
- Specific hardware capabilities utilized

**TECHNICAL IMPROVEMENTS**
Identify measurable technical improvements:
- Performance gains (quantified)
- Resource efficiency improvements
- Novel technical capabilities
- Solutions to previously unsolved technical problems

**COMPLIANCE ASSESSMENT**
1. Is this invention Alice-compliant?
2. Confidence level (0.0-1.0)
3. Specific recommendations to strengthen Alice compliance
4. Suggested claim language amendments

Return response as JSON with this structure:
{{
    "contains_abstract_idea": true/false,
    "abstract_idea_type": "type or null",
    "abstract_idea_explanation": "detailed explanation",
    "has_inventive_concept": true/false,
    "inventive_concept_elements": ["element 1", "element 2", ...],
    "technical_improvements": ["improvement 1", "improvement 2", ...],
    "hardware_limitations": ["limitation 1", "limitation 2", ...],
    "gpu_necessity_explanation": "why GPU is necessary",
    "non_generic_components": ["component 1", "component 2", ...],
    "alice_compliant": true/false,
    "confidence_score": 0.0-1.0,
    "recommendations": ["recommendation 1", "recommendation 2", ...],
    "claim_amendments": ["amendment 1", "amendment 2", ...]
}}

Be thorough and specific. Base analysis on 2019 Patent Eligibility Guidance (PEG).
Return ONLY valid JSON.
"""

        result_json = await self.chat(analysis_prompt)

        # Parse result
        try:
            if "```json" in result_json:
                json_text = result_json.split("```json")[1].split("```")[0].strip()
            elif "```" in result_json:
                json_text = result_json.split("```")[1].split("```")[0].strip()
            else:
                json_text = result_json.strip()

            result_data = json.loads(json_text)
            alice_result = AliceTestResult(**result_data)

            self.log(f"Alice analysis complete. Compliant: {alice_result.alice_compliant}, "
                    f"Confidence: {alice_result.confidence_score:.2f}")

            return alice_result

        except Exception as e:
            self.log(f"Error parsing Alice test result: {e}", "error")
            self.log(f"JSON response: {result_json}", "error")
            raise

    def _format_list(self, items: List[str]) -> str:
        """Format list items for prompt."""
        if not items:
            return "None specified"
        return "\n".join(f"- {item}" for item in items)

    def _format_hardware(self, components: List[Any]) -> str:
        """Format hardware components for prompt."""
        if not components:
            return "None specified"

        lines = []
        for comp in components:
            lines.append(f"- {comp.name} ({comp.type}): {comp.purpose}")
        return "\n".join(lines)

    def _format_complexity(self, complexity: Any) -> str:
        """Format computational complexity for prompt."""
        if not complexity:
            return "Not specified"

        return f"""Time: {complexity.time_complexity}
Space: {complexity.space_complexity}
Paper & Pencil Feasible: {complexity.paper_and_pencil_feasible}
Justification: {complexity.hardware_requirement_justification}
"""

    async def generate_alice_compliant_claims(
        self,
        invention: InventionProfile,
        alice_result: AliceTestResult
    ) -> List[str]:
        """
        Generate Alice-compliant claim language.

        Args:
            invention: InventionProfile
            alice_result: AliceTestResult with recommendations

        Returns:
            List of suggested claim amendments
        """
        prompt = f"""Based on this Alice analysis, generate improved claim language that strengthens patent eligibility.

Invention: {invention.title}

Alice Analysis:
- Contains Abstract Idea: {alice_result.contains_abstract_idea}
- Has Inventive Concept: {alice_result.has_inventive_concept}
- Recommendations: {', '.join(alice_result.recommendations)}

Current Issues:
{self._format_list(alice_result.claim_amendments)}

Generate 3-5 sample independent claims that:
1. Emphasize hardware requirements (GPU, specialized processors)
2. Highlight technical improvements (with metrics)
3. Demonstrate inventive concept
4. Avoid "generic computer" language
5. Show why it's not abstract

Format as independent claims (not dependent claims).
Use proper patent claim format:
"A system/method/apparatus comprising: [elements]..."

Return as JSON array of claim strings.
"""

        response = await self.chat(prompt)

        try:
            if "```json" in response:
                json_text = response.split("```json")[1].split("```")[0].strip()
            else:
                json_text = response.strip()

            claims = json.loads(json_text)
            return claims if isinstance(claims, list) else [claims]

        except Exception as e:
            self.log(f"Error generating claims: {e}", "error")
            return []
