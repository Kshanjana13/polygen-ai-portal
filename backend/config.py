"""
Central provider registry.
Adding a new provider requires ONLY:
  1. One adapter file under backend/adapters/
  2. One entry in PROVIDER_CLASSES below.
"""
from __future__ import annotations

import os
from typing import Dict, List, Type
from dotenv import load_dotenv

from adapters.base import BaseAdapter
from adapters import (
    GroqAdapter,
    OpenAIAdapter,
    AnthropicAdapter,
    GeminiAdapter,
    XAIAdapter,
    MistralAdapter,
    CohereAdapter,
    DeepSeekAdapter,
    OpenRouterAdapter,
    HuggingFaceAdapter,
    ElevenLabsAdapter,
    RunwayAdapter,
)

load_dotenv()

PROVIDER_CLASSES: List[Type[BaseAdapter]] = [
    GroqAdapter,
    OpenAIAdapter,
    AnthropicAdapter,
    GeminiAdapter,
    XAIAdapter,
    MistralAdapter,
    CohereAdapter,
    DeepSeekAdapter,
    OpenRouterAdapter,
    HuggingFaceAdapter,
    ElevenLabsAdapter,
    RunwayAdapter,
]

MODALITIES = {
    "text": [
        {"id": "chat", "label": "Chat"},
        {"id": "qa", "label": "Question Answering"},
        {"id": "translation", "label": "Translation"},
        {"id": "code", "label": "Code Help"},
    ],
    "audio": [
        {"id": "stt", "label": "Speech to Text"},
        {"id": "tts", "label": "Text to Speech"},
    ],
    "image": [
        {"id": "image_understanding", "label": "Image Understanding"},
        {"id": "image_generation", "label": "Image Generation"},
    ],
    "video": [
        {"id": "video_generation", "label": "Video Generation"},
        {"id": "video_summary", "label": "Video Summarisation"},
    ],
}


def build_registry() -> Dict[str, BaseAdapter]:
    registry: Dict[str, BaseAdapter] = {}
    for cls in PROVIDER_CLASSES:
        key = os.getenv(cls.env_key, "")
        registry[cls.provider_id] = cls(api_key=key)
    return registry
