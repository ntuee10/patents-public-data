"""
Patent Agent Orchestrator - Coordinates all agents in the patent generation workflow.
"""

import asyncio
import logging
from typing import Optional, List
from pathlib import Path

from models import (
    InventionProfile, PatentDraft, ExaminationReport,
    FilingPackage, Amendment
)
from agents.idea_capture_agent import IdeaCaptureAgent
from agents.alice_analyzer import AliceTestAnalyzer
from agents.patent_writer_agent import PatentWriterAgent
from agents.examiner_agent import USPTOExaminerAgent
from agents.filing_agent import FilingAgent
from utils.prior_art_search import PriorArtSearcher
from utils.figure_generator import FigureGenerator
from utils.exporters import PatentExporter
from config import Config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PatentAgentOrchestrator:
    """
    Orchestrates the complete patent application generation workflow.

    Workflow:
    1. Capture invention idea
    2. Search for prior art
    3. Analyze Alice compliance
    4. Generate patent draft
    5. Generate figures
    6. Review with examiner agent
    7. Iterate with filing agent until approved
    8. Export to all formats
    """

    def __init__(self, max_iterations: int = 3):
        """
        Initialize orchestrator.

        Args:
            max_iterations: Maximum examiner-filing iterations
        """
        self.max_iterations = max_iterations

        # Initialize all agents
        logger.info("Initializing patent agent system...")
        self.idea_capture_agent = IdeaCaptureAgent()
        self.alice_analyzer = AliceTestAnalyzer()
        self.patent_writer = PatentWriterAgent()
        self.examiner_agent = USPTOExaminerAgent()
        self.filing_agent = FilingAgent()

        # Initialize utilities
        self.prior_art_searcher = PriorArtSearcher()
        self.figure_generator = FigureGenerator()
        self.exporter = PatentExporter()

        logger.info("Patent agent system initialized successfully")

    async def generate_patent_application(
        self,
        user_idea: str,
        interactive: bool = False
    ) -> FilingPackage:
        """
        Generate complete patent application from user idea.

        Args:
            user_idea: User's invention description
            interactive: Whether to use interactive mode

        Returns:
            Complete FilingPackage with all outputs
        """
        logger.info("=" * 80)
        logger.info("STARTING PATENT APPLICATION GENERATION")
        logger.info("=" * 80)

        # Step 1: Capture Invention Idea
        logger.info("\n[STEP 1/8] Capturing invention idea...")
        invention_profile = await self.idea_capture_agent.execute(user_idea)
        logger.info(f"✓ Captured: {invention_profile.title}")
        logger.info(f"  Technical Field: {invention_profile.technical_field.value}")
        logger.info(f"  Hardware Components: {len(invention_profile.hardware_components)}")

        # Step 2: Search for Prior Art
        logger.info("\n[STEP 2/8] Searching for prior art...")
        prior_art = await self.prior_art_searcher.search(invention_profile, max_results=20)
        logger.info(f"✓ Found {len(prior_art)} prior art references")
        if prior_art:
            logger.info(f"  Top reference: {prior_art[0].title} (similarity: {prior_art[0].similarity_score:.2f})")

        # Analyze differences from prior art
        if prior_art and hasattr(self.alice_analyzer, 'client'):
            logger.info("  Analyzing differences from prior art...")
            for art in prior_art[:5]:
                differences = await self.prior_art_searcher.analyze_differences(
                    invention_profile, art, self.alice_analyzer.client
                )
                art.key_differences = differences

        # Step 3: Analyze Alice Compliance
        logger.info("\n[STEP 3/8] Analyzing Alice Corp. v. CLS Bank compliance...")
        alice_result = await self.alice_analyzer.execute(invention_profile)
        logger.info(f"✓ Alice Analysis Complete")
        logger.info(f"  Contains Abstract Idea: {alice_result.contains_abstract_idea}")
        logger.info(f"  Has Inventive Concept: {alice_result.has_inventive_concept}")
        logger.info(f"  Alice Compliant: {alice_result.alice_compliant}")
        logger.info(f"  Confidence: {alice_result.confidence_score:.1%}")

        if not alice_result.alice_compliant:
            logger.warning("  ⚠ Alice compliance issues detected. Will address in drafting.")
            logger.info(f"  Recommendations: {len(alice_result.recommendations)}")

        # Step 4: Generate Patent Draft
        logger.info("\n[STEP 4/8] Generating patent application draft...")
        patent_draft = await self.patent_writer.execute(
            invention_profile,
            prior_art,
            alice_result
        )
        logger.info(f"✓ Patent draft generated")
        logger.info(f"  Title: {patent_draft.title}")
        logger.info(f"  Claims: {len(patent_draft.claims)}")
        logger.info(f"  Figures: {len(patent_draft.figures)}")

        # Step 5: Generate Figures
        logger.info("\n[STEP 5/8] Generating patent figures...")
        if patent_draft.figures:
            patent_draft.figures = self.figure_generator.generate_all_figures(
                patent_draft.figures,
                invention_profile
            )
            logger.info(f"✓ Generated {len(patent_draft.figures)} figures")
        else:
            logger.info("  No figures specified")

        # Step 6: Examiner Review & Iterative Improvement
        logger.info("\n[STEP 6/8] USPTO Examiner review and iterative improvement...")
        examination_reports = []
        all_amendments = []

        for iteration in range(self.max_iterations):
            logger.info(f"\n  --- Iteration {iteration + 1}/{self.max_iterations} ---")

            # Examine patent draft
            examination_report = await self.examiner_agent.execute(patent_draft)
            examination_reports.append(examination_report)

            logger.info(f"  Examination Result: {examination_report.recommendation.upper()}")
            logger.info(f"  Overall Score: {examination_report.overall_score:.1f}/100")
            logger.info(f"  - Alice Compliance: {examination_report.alice_compliance_score:.1f}/100")
            logger.info(f"  - Novelty: {examination_report.novelty_score:.1f}/100")
            logger.info(f"  - Clarity: {examination_report.clarity_score:.1f}/100")
            logger.info(f"  Objections: {len(examination_report.objections)}")

            # Check if approved
            if examination_report.recommendation == "allowance":
                logger.info("  ✓ EXAMINER APPROVED - Application ready for filing!")
                break

            if iteration == self.max_iterations - 1:
                logger.warning(f"  ⚠ Reached maximum iterations ({self.max_iterations})")
                logger.warning("  Application may need manual review")
                break

            # Generate amendments
            logger.info(f"  Filing Agent addressing {len(examination_report.objections)} objections...")
            patent_draft, amendments = await self.filing_agent.execute(
                patent_draft,
                examination_report
            )
            all_amendments.extend(amendments)

            logger.info(f"  ✓ Generated {len(amendments)} amendments")

        # Step 7: Create Filing Package
        logger.info("\n[STEP 7/8] Creating filing package...")
        filing_package = FilingPackage(
            patent_draft=patent_draft,
            examination_reports=examination_reports,
            amendments=all_amendments,
            final_status="approved_by_examiner" if examination_reports[-1].recommendation == "allowance" else "needs_revision"
        )
        logger.info(f"✓ Filing package created")
        logger.info(f"  Status: {filing_package.final_status}")
        logger.info(f"  Examination iterations: {len(examination_reports)}")
        logger.info(f"  Total amendments: {len(all_amendments)}")

        # Step 8: Export to All Formats
        logger.info("\n[STEP 8/8] Exporting to all formats (Markdown, LaTeX, Word)...")
        filing_package = self.exporter.export_all_formats(filing_package)
        logger.info("✓ Export complete")
        if filing_package.markdown_path:
            logger.info(f"  Markdown: {filing_package.markdown_path}")
        if filing_package.latex_path:
            logger.info(f"  LaTeX: {filing_package.latex_path}")
        if filing_package.word_path:
            logger.info(f"  Word: {filing_package.word_path}")

        # Final Summary
        logger.info("\n" + "=" * 80)
        logger.info("PATENT APPLICATION GENERATION COMPLETE")
        logger.info("=" * 80)
        logger.info(f"Title: {patent_draft.title}")
        logger.info(f"Claims: {len(patent_draft.claims)}")
        logger.info(f"Figures: {len(patent_draft.figures)}")
        logger.info(f"Final Status: {filing_package.final_status.upper()}")
        logger.info(f"Alice Compliance: {alice_result.alice_compliant} (Confidence: {alice_result.confidence_score:.1%})")
        logger.info(f"Examiner Score: {examination_reports[-1].overall_score:.1f}/100")
        logger.info("=" * 80)

        return filing_package

    async def run_interactive(self) -> FilingPackage:
        """
        Run in interactive mode - ask user for input.

        Returns:
            Complete FilingPackage
        """
        print("\n" + "=" * 80)
        print("PATENT AGENT GENERATOR - Interactive Mode")
        print("=" * 80)
        print("\nThis system will help you generate a professional patent application.")
        print("Please describe your invention in detail.\n")

        print("Include:")
        print("- What problem does it solve?")
        print("- How does it work?")
        print("- What hardware/software is involved?")
        print("- Why is it innovative?")
        print("- What are the computational requirements?")
        print("\nYour invention description (press Enter twice when done):\n")

        lines = []
        while True:
            line = input()
            if line == "" and len(lines) > 0 and lines[-1] == "":
                break
            lines.append(line)

        user_idea = "\n".join(lines).strip()

        if not user_idea:
            raise ValueError("No invention description provided")

        return await self.generate_patent_application(user_idea, interactive=True)


async def main():
    """Main entry point for command-line usage."""
    import sys

    # Validate configuration
    is_valid, messages = Config.validate()
    if not is_valid:
        print("ERROR: Configuration validation failed:")
        for msg in messages:
            print(f"  - {msg}")
        print("\nPlease configure your API keys in .env file (see .env.example)")
        sys.exit(1)

    print("Configuration validated successfully\n")

    # Check for command-line argument
    if len(sys.argv) > 1:
        # Use command-line argument as invention description
        user_idea = " ".join(sys.argv[1:])
        orchestrator = PatentAgentOrchestrator(max_iterations=3)
        filing_package = await orchestrator.generate_patent_application(user_idea)
    else:
        # Interactive mode
        orchestrator = PatentAgentOrchestrator(max_iterations=3)
        filing_package = await orchestrator.run_interactive()

    print(f"\n✓ Patent application generated successfully!")
    print(f"\nOutput files:")
    if filing_package.markdown_path:
        print(f"  - Markdown: {filing_package.markdown_path}")
    if filing_package.latex_path:
        print(f"  - LaTeX: {filing_package.latex_path}")
    if filing_package.word_path:
        print(f"  - Word: {filing_package.word_path}")

    return filing_package


if __name__ == "__main__":
    asyncio.run(main())
