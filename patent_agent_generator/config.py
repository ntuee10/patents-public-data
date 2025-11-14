"""
Configuration management for Patent Agent Generator.
Loads API keys and settings from environment variables.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)


class Config:
    """Configuration class for Patent Agent Generator."""

    # API Keys
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    GOOGLE_SEARCH_API_KEY: str = os.getenv("GOOGLE_SEARCH_API_KEY", "")
    GOOGLE_SEARCH_ENGINE_ID: str = os.getenv("GOOGLE_SEARCH_ENGINE_ID", "")
    USPTO_API_KEY: str = os.getenv("USPTO_API_KEY", "")

    # Google Cloud Configuration
    GOOGLE_CLOUD_PROJECT_ID: str = os.getenv("GOOGLE_CLOUD_PROJECT_ID", "")
    GOOGLE_APPLICATION_CREDENTIALS: str = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")

    # LangSmith Configuration
    LANGCHAIN_TRACING_V2: bool = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
    LANGCHAIN_API_KEY: str = os.getenv("LANGCHAIN_API_KEY", "")
    LANGCHAIN_PROJECT: str = os.getenv("LANGCHAIN_PROJECT", "patent-agent-generator")

    # Model Configuration
    DEFAULT_LLM_MODEL: str = os.getenv("DEFAULT_LLM_MODEL", "claude-3-5-sonnet-20241022")
    DEFAULT_TEMPERATURE: float = float(os.getenv("DEFAULT_TEMPERATURE", "0.3"))
    MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "8000"))

    # Output Configuration
    OUTPUT_DIRECTORY: Path = Path(os.getenv("OUTPUT_DIRECTORY", "./output"))
    FIGURE_DPI: int = int(os.getenv("FIGURE_DPI", "300"))
    FIGURE_FORMAT: str = os.getenv("FIGURE_FORMAT", "png")

    # USPTO Configuration
    USPTO_MPEP_VERSION: str = "E9R-10.2019"

    @classmethod
    def validate(cls) -> tuple[bool, list[str]]:
        """
        Validate that required API keys are present.

        Returns:
            Tuple of (is_valid, list of missing keys)
        """
        missing = []

        if not cls.ANTHROPIC_API_KEY:
            missing.append("ANTHROPIC_API_KEY (required for main LLM)")

        # Optional but recommended
        warnings = []
        if not cls.GOOGLE_CLOUD_PROJECT_ID:
            warnings.append("GOOGLE_CLOUD_PROJECT_ID (recommended for prior art search)")
        if not cls.GOOGLE_SEARCH_API_KEY:
            warnings.append("GOOGLE_SEARCH_API_KEY (recommended for web search)")

        is_valid = len(missing) == 0
        all_messages = missing + warnings

        return is_valid, all_messages

    @classmethod
    def setup_google_credentials(cls):
        """Set up Google Cloud credentials if available."""
        if cls.GOOGLE_APPLICATION_CREDENTIALS:
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cls.GOOGLE_APPLICATION_CREDENTIALS

    @classmethod
    def create_output_directory(cls):
        """Create output directory if it doesn't exist."""
        cls.OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
        (cls.OUTPUT_DIRECTORY / "figures").mkdir(exist_ok=True)
        (cls.OUTPUT_DIRECTORY / "drafts").mkdir(exist_ok=True)
        (cls.OUTPUT_DIRECTORY / "final").mkdir(exist_ok=True)


# Initialize configuration
Config.setup_google_credentials()
Config.create_output_directory()


def get_config() -> Config:
    """Get the configuration instance."""
    return Config


if __name__ == "__main__":
    # Validate configuration
    is_valid, messages = Config.validate()

    if is_valid:
        print("✓ Configuration is valid!")
    else:
        print("✗ Configuration issues found:")

    for msg in messages:
        prefix = "  - MISSING: " if msg in messages[:len(messages)//2] else "  - WARNING: "
        print(f"{prefix}{msg}")

    if not is_valid:
        print("\nPlease copy .env.example to .env and fill in your API keys.")
