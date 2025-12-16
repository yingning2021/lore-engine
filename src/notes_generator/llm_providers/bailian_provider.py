"""Alibaba Cloud Bailian (百炼) LLM provider."""

import time
import logging
import io
import base64
from typing import List, Tuple, Dict, Any
from PIL import Image

try:
    import dashscope
    from dashscope import MultiModalConversation
    DASHSCOPE_AVAILABLE = True
except ImportError:
    DASHSCOPE_AVAILABLE = False
    dashscope = None
    MultiModalConversation = None

from config_utils import Config
from .base_provider import BaseLLMProvider

logger = logging.getLogger(__name__)


class BailianLLMProvider(BaseLLMProvider):
    """Alibaba Cloud Bailian (百炼) LLM provider implementation using DashScope."""

    def __init__(self, config: Config, api_key: str):
        if not DASHSCOPE_AVAILABLE:
            raise ImportError(
                "DashScope SDK is not installed. "
                "Please install it with: pip install dashscope>=1.24.6"
            )

        super().__init__(config, api_key)
        self.setup_bailian()

    def setup_bailian(self):
        """Setup Alibaba Cloud Bailian API."""
        try:
            # Configure API key for DashScope
            dashscope.api_key = self.api_key

            # Get model name from config (default to qwen3-vl-plus for multimodal)
            self.model_name = self.config.get("model_name", "qwen3-vl-plus")

            logger.info(f"Initialized Bailian provider with model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to set up Bailian API: {e}")
            raise

    def _encode_image_to_base64(self, pil_image: Image.Image) -> str:
        """
        Encode PIL Image to base64 data URL.

        Args:
            pil_image: PIL Image object

        Returns:
            Base64 encoded data URL string
        """
        bio = io.BytesIO()
        pil_image.save(bio, format='JPEG')
        image_bytes = bio.getvalue()
        encoded_string = base64.b64encode(image_bytes).decode('utf-8')
        return f"data:image/jpeg;base64,{encoded_string}"

    def _prepare_multimodal_messages(
        self,
        pil_images_list: List[Image.Image],
        user_prompt: str
    ) -> List[Dict[str, Any]]:
        """
        Prepare messages in DashScope MultiModalConversation format.

        Args:
            pil_images_list: List of PIL Image objects
            user_prompt: The prompt text

        Returns:
            List of messages in DashScope format
        """
        content = []

        # Add images first
        for img in pil_images_list:
            image_data_url = self._encode_image_to_base64(img)
            content.append({"image": image_data_url})

        # Add text prompt
        content.append({"text": user_prompt})

        messages = [
            {
                "role": "user",
                "content": content
            }
        ]

        return messages

    def generate_markdown_notes(
        self,
        pil_images_list: List[Image.Image],
        user_prompt: str,
        force_file_api: bool = False  # Ignored for Bailian
    ) -> Tuple[str, float]:
        """
        Generate markdown notes from images using Bailian.

        Args:
            pil_images_list: List of PIL Image objects
            user_prompt: The prompt to send to the model
            force_file_api: Not used for Bailian (kept for interface compatibility)

        Returns:
            Tuple of (generated markdown text, request timestamp)
        """
        messages = self._prepare_multimodal_messages(pil_images_list, user_prompt)

        for attempt in range(self.max_retries):
            try:
                self._rate_limit()

                # Call Bailian API
                response = MultiModalConversation.call(
                    model=self.model_name,
                    messages=messages,
                    api_key=self.api_key
                )

                current_request_time = time.time()
                self.last_request_time = current_request_time

                # Check response status
                if response.status_code == 200:
                    # Extract text from response
                    result_text = response.output.choices[0].message.content[0]["text"]
                    return result_text, current_request_time
                else:
                    error_msg = f"API request failed with status {response.status_code}: {response.message}"
                    logger.error(error_msg)
                    raise Exception(error_msg)

            except Exception as e:
                logger.error(f"Error during Bailian generation (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                else:
                    raise

    def generate_markdown_from_text(
        self,
        text_chunk: str,
        user_prompt: str
    ) -> Tuple[str, float]:
        """
        Generate markdown notes from text using Bailian.

        Args:
            text_chunk: The text content to process
            user_prompt: The prompt to send to the model

        Returns:
            Tuple of (generated markdown text, request timestamp)
        """
        # Prepare text-only messages
        full_text = f"{user_prompt}\n\nHere is the transcript chunk:\n\n{text_chunk}"
        messages = [
            {
                "role": "user",
                "content": [{"text": full_text}]
            }
        ]

        for attempt in range(self.max_retries):
            try:
                self._rate_limit()

                # For text-only, use a text model if specified, otherwise use the same model
                text_model = self.config.get("text_model_name", self.model_name)

                # Call Bailian API
                response = MultiModalConversation.call(
                    model=text_model,
                    messages=messages,
                    api_key=self.api_key
                )

                current_request_time = time.time()
                self.last_request_time = current_request_time

                # Check response status
                if response.status_code == 200:
                    result_text = response.output.choices[0].message.content[0]["text"]
                    return result_text, current_request_time
                else:
                    error_msg = f"API request failed with status {response.status_code}: {response.message}"
                    logger.error(error_msg)
                    raise Exception(error_msg)

            except Exception as e:
                logger.error(f"Error during Bailian text generation (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))
                else:
                    raise
