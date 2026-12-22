"""Hugging Face adapter — open inference models for text & image generation."""
from __future__ import annotations

import time
from typing import Any, Dict, Optional
from .base import AdapterError, BaseAdapter


class HuggingFaceAdapter(BaseAdapter):
    provider_id = "huggingface"
    display_name = "Hugging Face"
    group = "Aggregators & media"
    env_key = "HUGGINGFACE_API_KEY"
    base_url = "https://api-inference.huggingface.co/models"
    modalities = ["text", "image"]
    tasks = ["chat", "qa", "translation", "summarise", "image_generation"]

    def default_models(self):
        return [
            {
                "id": "meta-llama/Llama-3.2-3B-Instruct",
                "name": "Llama 3.2 3B Instruct",
                "tasks": ["chat", "qa", "translation", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 0.0,
                "output_cost_per_1m": 0.0,
                "speed_score": 86,
            },
            {
                "id": "black-forest-labs/FLUX.1-schnell",
                "name": "FLUX.1 Schnell",
                "tasks": ["image_generation"],
                "modalities": ["image"],
                "cost_per_unit": 0.003,
                "speed_score": 84,
            },
        ]

    async def run(self, task: str, model: str, prompt: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.is_configured:
            raise AdapterError("not_configured", "Hugging Face API key is not configured.", 400)
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        t0 = time.perf_counter()
        data = await self._post_json(f"{self.base_url}/{model}", headers, {"inputs": prompt})
        latency_ms = int((time.perf_counter() - t0) * 1000)
        text = data[0].get("generated_text", "") if isinstance(data, list) and data else str(data)
        return self._build_response(
            task=task,
            model=model,
            output_text=text,
            latency_ms=latency_ms,
            input_tokens=max(1, len(prompt) // 4),
            output_tokens=max(1, len(text) // 4),
        )
