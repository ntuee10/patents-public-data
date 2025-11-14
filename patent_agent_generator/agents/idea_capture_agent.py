"""
Idea Capture Agent - Extracts comprehensive invention details from user input.
"""

from typing import Optional, List, Dict, Any
from .base_agent import BaseAgent
from models import InventionProfile, HardwareComponent, ComputationalComplexity, TechnicalField
import json


class IdeaCaptureAgent(BaseAgent):
    """Agent that captures and structures invention ideas from users."""

    def __init__(self):
        super().__init__(
            name="Idea Capture Agent",
            role="Expert patent attorney specializing in technical invention disclosure interviews"
        )

    def create_system_prompt(self) -> str:
        """Create specialized system prompt for idea capture."""
        base_prompt = super().create_system_prompt()
        return f"""{base_prompt}

As the Idea Capture Agent, your role is to conduct a thorough technical interview to extract all necessary information for a patent application.

You must gather:
1. **Technical Problem**: What problem does this invention solve?
2. **Current Limitations**: What are the limitations of existing solutions?
3. **Proposed Solution**: How does this invention solve the problem?
4. **Key Innovations**: What makes this invention novel and non-obvious?
5. **Hardware Requirements**: What specific hardware is required (GPU, ASIC, FPGA, etc.)?
6. **Computational Complexity**: Why can't this be done with "paper and pencil"?
7. **Technical Improvements**: What measurable improvements does this provide?
8. **Implementation Details**: How is this actually implemented?

Special focus on Alice Corp. v. CLS Bank compliance:
- Identify any "abstract idea" elements
- Emphasize hardware limitations and requirements
- Document computational complexity
- Show why specialized hardware (GPU, etc.) is NECESSARY, not just convenient
- Demonstrate technical improvements to computer functionality

Be thorough but conversational. Ask follow-up questions to clarify technical details.
"""

    async def execute(self, user_input: str) -> InventionProfile:
        """
        Capture invention idea from user input.

        Args:
            user_input: User's description of their invention

        Returns:
            Structured InventionProfile
        """
        self.log("Starting invention capture process")

        # Step 1: Initial analysis of user input
        analysis_prompt = f"""Analyze this invention disclosure and extract key information:

User Input:
{user_input}

Please identify:
1. The main technical problem being solved
2. The proposed solution approach
3. Any mentioned hardware requirements (GPU, specialized processors, etc.)
4. The technical field (AI, hardware, software, etc.)
5. Key innovations mentioned
6. Any computational complexity considerations

Provide a structured analysis."""

        initial_analysis = await self.chat(analysis_prompt)
        self.log(f"Initial analysis complete")

        # Step 2: Generate follow-up questions for missing information
        followup_prompt = f"""Based on this invention disclosure:

{user_input}

And this initial analysis:
{initial_analysis}

Generate 5-7 specific technical questions that would help complete a patent application.
Focus on:
- Hardware requirements and why they're necessary
- Computational complexity (time/space complexity)
- Why existing solutions are inadequate
- Measurable technical improvements
- Specific implementation details
- Why this cannot be done with "paper and pencil"

Return as a JSON array of questions."""

        questions_response = await self.chat(followup_prompt)

        # Extract questions
        try:
            if "```json" in questions_response:
                json_text = questions_response.split("```json")[1].split("```")[0].strip()
            else:
                json_text = questions_response
            questions = json.loads(json_text)
        except:
            # Fallback: parse as list
            questions = [
                "What specific hardware components (GPU, CPU, FPGA, ASIC) are required?",
                "What is the computational complexity (time and space) of your solution?",
                "Why is specialized hardware necessary (not just faster)?",
                "What measurable improvements does your invention provide?",
                "What are the specific limitations of existing solutions?"
            ]

        # Step 3: For now, auto-answer questions based on user input
        # In interactive mode, these would be asked to the user
        qa_prompt = f"""Based on the original invention disclosure:

{user_input}

Answer these technical questions to the best of your ability based on the information provided.
If information is not available, make reasonable technical inferences but note assumptions.

Questions:
{json.dumps(questions, indent=2)}

Provide detailed technical answers."""

        answers = await self.chat(qa_prompt)
        self.log("Generated detailed technical analysis")

        # Step 4: Create structured InventionProfile
        profile_prompt = f"""Create a complete InventionProfile based on:

Original Disclosure:
{user_input}

Initial Analysis:
{initial_analysis}

Detailed Q&A:
{answers}

Generate a JSON object with this structure:
{{
    "title": "Concise invention title",
    "technical_field": "primary field (e.g., artificial_intelligence, hardware, software)",
    "inventors": ["inventor names if mentioned"],
    "technical_problem": "Clear statement of technical problem",
    "current_limitations": "Limitations of existing solutions",
    "proposed_solution": "How this invention solves the problem",
    "key_innovations": ["innovation 1", "innovation 2", ...],
    "implementation_details": "Detailed implementation description",
    "hardware_components": [
        {{
            "name": "component name",
            "type": "GPU/CPU/FPGA/ASIC",
            "purpose": "why it's needed",
            "specifications": {{"key": "value"}}
        }}
    ],
    "software_components": ["component names"],
    "algorithms": ["algorithm names"],
    "computational_complexity": {{
        "time_complexity": "O(n) notation",
        "space_complexity": "O(n) notation",
        "paper_and_pencil_feasible": false,
        "hardware_requirement_justification": "why hardware is essential"
    }},
    "gpu_requirements": "specific GPU requirements if applicable",
    "parallel_processing": "parallel processing details",
    "abstract_idea_elements": ["any abstract idea elements present"],
    "inventive_concept_elements": ["concrete inventive elements"],
    "technical_improvements": ["measurable improvements"],
    "use_cases": ["use case 1", "use case 2"],
    "advantages": ["advantage 1", "advantage 2"],
    "potential_embodiments": ["embodiment 1", "embodiment 2"]
}}

Be thorough and specific. For hardware requirements, emphasize why specialized hardware is NECESSARY (not optional).
Ensure all fields are populated with meaningful content.

Return ONLY valid JSON."""

        profile_json = await self.chat(profile_prompt)

        # Parse into InventionProfile
        try:
            if "```json" in profile_json:
                json_text = profile_json.split("```json")[1].split("```")[0].strip()
            elif "```" in profile_json:
                json_text = profile_json.split("```")[1].split("```")[0].strip()
            else:
                json_text = profile_json.strip()

            profile_data = json.loads(json_text)

            # Convert computational_complexity if present
            if "computational_complexity" in profile_data and profile_data["computational_complexity"]:
                profile_data["computational_complexity"] = ComputationalComplexity(
                    **profile_data["computational_complexity"]
                )

            # Convert hardware_components if present
            if "hardware_components" in profile_data:
                profile_data["hardware_components"] = [
                    HardwareComponent(**comp) for comp in profile_data["hardware_components"]
                ]

            # Convert technical_field to enum
            if "technical_field" in profile_data:
                field_value = profile_data["technical_field"].lower().replace(" ", "_")
                try:
                    profile_data["technical_field"] = TechnicalField(field_value)
                except ValueError:
                    profile_data["technical_field"] = TechnicalField.OTHER

            invention_profile = InventionProfile(**profile_data)
            self.log(f"Successfully created InventionProfile: {invention_profile.title}")

            return invention_profile

        except Exception as e:
            self.log(f"Error creating InventionProfile: {e}", "error")
            self.log(f"JSON response: {profile_json}", "error")
            raise

    async def interactive_capture(self) -> InventionProfile:
        """
        Interactive mode: Ask user questions directly.

        Returns:
            InventionProfile from interactive session
        """
        print("\n" + "="*80)
        print("PATENT IDEA CAPTURE - Interactive Mode")
        print("="*80 + "\n")

        print("Please describe your invention in detail. Include:")
        print("- What problem it solves")
        print("- How it works")
        print("- What hardware/software is involved")
        print("- Why it's innovative")
        print("\nYour description:\n")

        user_input = input("> ")

        # Use standard execute method
        return await self.execute(user_input)
