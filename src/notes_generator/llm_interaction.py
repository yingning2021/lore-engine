"""
Backward compatibility wrapper for LLMInteraction.

This module provides a backward-compatible interface while using the new
provider-based architecture internally.
"""

import logging
from typing import List, Tuple
from PIL import Image

from config_utils import Config
from notes_generator.llm_providers import create_llm_provider, BaseLLMProvider

logger = logging.getLogger(__name__)


class LLMInteraction:
    """
    Backward-compatible wrapper for LLM interactions.

    This class maintains the same interface as before but now uses the provider-based
    architecture internally, supporting both Gemini and Alibaba Cloud Bailian.
    """

    def __init__(self, config: Config, api_key: str):
        """
        Initialize LLM interaction with the configured provider.

        Args:
            config: Configuration object
            api_key: API key for authentication
        """
        if not api_key:
            raise ValueError("LLMInteraction requires a valid API key for initialization.")

        self.config = config
        self.api_key = api_key

        # Create the appropriate provider based on config
        self.provider: BaseLLMProvider = create_llm_provider(config, api_key)

        logger.info(f"Initialized LLMInteraction with provider: {config.get('llm_provider', 'gemini')}")

    def generate_markdown_notes(
        self,
        pil_images_list: List[Image.Image],
        user_prompt: str,
        force_file_api: bool = False
    ) -> Tuple[str, float]:
        """
        Generate markdown notes from images using the configured LLM provider.

        Args:
            pil_images_list: List of PIL Image objects
            user_prompt: The prompt to send to the model
            force_file_api: Force using File API (provider-specific)

        Returns:
            Tuple of (generated markdown text, request timestamp)
        """
        return self.provider.generate_markdown_notes(pil_images_list, user_prompt, force_file_api)

    def generate_markdown_from_text(
        self,
        text_chunk: str,
        user_prompt: str
    ) -> Tuple[str, float]:
        """
        Generate markdown notes from text using the configured LLM provider.

        Args:
            text_chunk: The text content to process
            user_prompt: The prompt to send to the model

        Returns:
            Tuple of (generated markdown text, request timestamp)
        """
        return self.provider.generate_markdown_from_text(text_chunk, user_prompt)