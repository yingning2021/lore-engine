"""Base class for LLM providers."""

from abc import ABC, abstractmethod
from typing import List, Tuple
from PIL import Image
import logging

from config_utils import Config

logger = logging.getLogger(__name__)


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    def __init__(self, config: Config, api_key: str):
        """
        Initialize the LLM provider.

        Args:
            config: Configuration object
            api_key: API key for authentication
        """
        if not api_key:
            raise ValueError("LLM provider requires a valid API key for initialization.")
        self.config = config
        self.api_key = api_key
        self.last_request_time = 0
        self.max_retries = self.config.get("max_retries", 3)
        self.retry_delay = self.config.get("retry_delay", 5)

    @abstractmethod
    def generate_markdown_notes(
        self,
        pil_images_list: List[Image.Image],
        user_prompt: str,
        force_file_api: bool = False
    ) -> Tuple[str, float]:
        """
        Generate markdown notes from images.

        Args:
            pil_images_list: List of PIL Image objects
            user_prompt: The prompt to send to the model
            force_file_api: Force using File API even for small images (provider-specific)

        Returns:
            Tuple of (generated markdown text, request timestamp)
        """
        pass

    @abstractmethod
    def generate_markdown_from_text(
        self,
        text_chunk: str,
        user_prompt: str
    ) -> Tuple[str, float]:
        """
        Generate markdown notes from text.

        Args:
            text_chunk: The text content to process
            user_prompt: The prompt to send to the model

        Returns:
            Tuple of (generated markdown text, request timestamp)
        """
        pass

    def _rate_limit(self):
        """Handle rate limiting between requests."""
        import time
        request_interval = self.config.get("request_interval", 12)
        elapsed_time = time.time() - self.last_request_time
        if elapsed_time < request_interval:
            wait_time = request_interval - elapsed_time
            logger.info(f"Rate limiting: waiting {wait_time:.2f} seconds")
            time.sleep(wait_time)
