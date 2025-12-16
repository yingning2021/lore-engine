"""Factory function for creating LLM providers."""

import logging
from typing import Optional

from config_utils import Config
from .base_provider import BaseLLMProvider
from .gemini_provider import GeminiLLMProvider
from .bailian_provider import BailianLLMProvider

logger = logging.getLogger(__name__)


def create_llm_provider(config: Config, api_key: str, provider: Optional[str] = None) -> BaseLLMProvider:
    """
    Factory function to create the appropriate LLM provider.

    Args:
        config: Configuration object
        api_key: API key for authentication
        provider: Provider name ('gemini' or 'bailian'). If None, autodetect from config.

    Returns:
        An instance of BaseLLMProvider (either GeminiLLMProvider or BailianLLMProvider)

    Raises:
        ValueError: If the provider is not supported
    """
    # Autodetect provider from config if not specified
    if provider is None:
        provider = config.get("llm_provider", "gemini").lower()

    logger.info(f"Creating LLM provider: {provider}")

    if provider == "gemini":
        return GeminiLLMProvider(config, api_key)
    elif provider == "bailian":
        return BailianLLMProvider(config, api_key)
    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}. "
            f"Supported providers: 'gemini', 'bailian'"
        )
