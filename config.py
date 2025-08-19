"""
Configuration management for API keys and model selection
"""
import os
from typing import Optional
from enum import Enum


class LLMProvider(str, Enum):
    OPENAI = "openai"
    AZURE_OPENAI = "azure_openai"
    GEMINI = "gemini"
    CLAUDE = "claude"


class Config:
    """Configuration class for API keys and model settings"""

    # LLM Provider Selection
    DEFAULT_LLM_PROVIDER = LLMProvider(
        os.getenv("DEFAULT_LLM_PROVIDER", "openai"))

    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL",
                             "gpt-4o")  # the newest OpenAI model is "gpt-4o"

    # Azure OpenAI Configuration
    AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    AZURE_OPENAI_MODEL = os.getenv("AZURE_OPENAI_MODEL", "gpt-4o")
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION",
                                         "2024-02-01")

    #AIzaSyA5rKQr3W__WEDMopavYWai3PtAFq9Tqyw
    # Google Gemini Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL",
                             "gemini-2.5-flash")  # newest Gemini model

    # Claude/Anthropic Configuration (via AWS Bedrock)
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY = os.getenv(
        "AWS_SECRET_ACCESS_KEY", "")
    AWS_REGION = os.getenv("us-west-2")
    CLAUDE_MODEL = os.getenv("CLAUDE_MODEL",
                             "claude-sonnet-4-20250514")  # newest Claude model

    # Direct Anthropic API (alternative to Bedrock)
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

    @classmethod
    def get_api_key_for_provider(cls, provider: LLMProvider) -> Optional[str]:
        """Get the appropriate API key for the given provider"""
        key_mapping = {
            LLMProvider.OPENAI: cls.OPENAI_API_KEY,
            LLMProvider.AZURE_OPENAI: cls.AZURE_OPENAI_API_KEY,
            LLMProvider.GEMINI: cls.GEMINI_API_KEY,
            LLMProvider.CLAUDE: cls.ANTHROPIC_API_KEY or cls.AWS_ACCESS_KEY_ID
        }
        return key_mapping.get(provider)

    @classmethod
    def get_model_for_provider(cls, provider: LLMProvider) -> str:
        """Get the default model for the given provider"""
        model_mapping = {
            LLMProvider.OPENAI: cls.OPENAI_MODEL,
            LLMProvider.AZURE_OPENAI: cls.AZURE_OPENAI_MODEL,
            LLMProvider.GEMINI: cls.GEMINI_MODEL,
            LLMProvider.CLAUDE: cls.CLAUDE_MODEL
        }
        return model_mapping.get(provider, "")

    @classmethod
    def validate_provider_config(cls, provider: LLMProvider) -> bool:
        """Validate that the necessary configuration exists for a provider"""
        if provider == LLMProvider.OPENAI:
            return bool(cls.OPENAI_API_KEY)
        elif provider == LLMProvider.AZURE_OPENAI:
            return bool(cls.AZURE_OPENAI_API_KEY and cls.AZURE_OPENAI_ENDPOINT)
        elif provider == LLMProvider.GEMINI:
            return bool(cls.GEMINI_API_KEY)
        elif provider == LLMProvider.CLAUDE:
            return bool(cls.ANTHROPIC_API_KEY or
                        (cls.AWS_ACCESS_KEY_ID and cls.AWS_SECRET_ACCESS_KEY))
        return False


# Global config instance
config = Config()
