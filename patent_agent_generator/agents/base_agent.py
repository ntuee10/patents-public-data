"""
Base agent class for all patent generation agents.
Provides common functionality and interface.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from anthropic import Anthropic
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all agents in the patent generation system."""

    def __init__(
        self,
        name: str,
        role: str,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ):
        """
        Initialize base agent.

        Args:
            name: Agent name
            role: Agent role/description
            model: LLM model to use (defaults to config)
            temperature: Temperature for generation (defaults to config)
        """
        self.name = name
        self.role = role
        self.model = model or Config.DEFAULT_LLM_MODEL
        self.temperature = temperature or Config.DEFAULT_TEMPERATURE

        # Initialize Anthropic client
        if not Config.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not found in configuration")

        self.client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        self.conversation_history: list[Dict[str, str]] = []

        logger.info(f"Initialized {self.name} ({self.role})")

    def create_system_prompt(self) -> str:
        """
        Create the system prompt for this agent.

        Returns:
            System prompt string
        """
        return f"""You are {self.name}, a specialized AI agent for patent application generation.

Role: {self.role}

You are an expert in:
- United States Patent and Trademark Office (USPTO) regulations and procedures
- Manual of Patent Examining Procedure (MPEP)
- Patent law including 35 U.S.C. §§ 101, 102, 103, and 112
- Alice Corp. v. CLS Bank International and Mayo v. Prometheus precedents
- Technical patent drafting and claim construction
- Prior art analysis and patentability assessment

Your outputs must be professional, precise, and compliant with USPTO requirements.
Always consider the Alice/Mayo framework for patent eligibility, especially for software and AI inventions.
Emphasize hardware requirements, technical improvements, and computational complexity when relevant."""

    @abstractmethod
    async def execute(self, input_data: Any) -> Any:
        """
        Execute the agent's main task.

        Args:
            input_data: Input data for the agent

        Returns:
            Agent's output
        """
        pass

    async def chat(
        self,
        message: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        Send a message to the LLM and get a response.

        Args:
            message: User message
            system_prompt: Optional system prompt override
            max_tokens: Optional max tokens override

        Returns:
            LLM response
        """
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens or Config.MAX_TOKENS,
                temperature=self.temperature,
                system=system_prompt or self.create_system_prompt(),
                messages=[{"role": "user", "content": message}]
            )

            # Extract text from response
            if response.content and len(response.content) > 0:
                return response.content[0].text

            return ""

        except Exception as e:
            logger.error(f"Error in {self.name} chat: {e}")
            raise

    async def structured_chat(
        self,
        message: str,
        response_format: type,
        system_prompt: Optional[str] = None,
    ) -> Any:
        """
        Send a message and get a structured response.

        Args:
            message: User message
            response_format: Pydantic model for response structure
            system_prompt: Optional system prompt override

        Returns:
            Structured response as Pydantic model instance
        """
        # Add JSON formatting instruction to message
        json_instruction = f"""
Please provide your response as valid JSON matching this schema:
{response_format.model_json_schema()}

Return ONLY the JSON object, no additional text.
"""

        full_message = f"{message}\n\n{json_instruction}"
        response_text = await self.chat(full_message, system_prompt)

        # Parse JSON response
        import json
        try:
            # Extract JSON from response (may be wrapped in markdown)
            if "```json" in response_text:
                json_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                json_text = response_text.split("```")[1].split("```")[0].strip()
            else:
                json_text = response_text.strip()

            json_data = json.loads(json_text)
            return response_format(**json_data)

        except Exception as e:
            logger.error(f"Error parsing structured response: {e}")
            logger.error(f"Response text: {response_text}")
            raise

    def log(self, message: str, level: str = "info"):
        """
        Log a message.

        Args:
            message: Message to log
            level: Log level (info, warning, error)
        """
        log_func = getattr(logger, level, logger.info)
        log_func(f"[{self.name}] {message}")
