"""Anthropic adapter — Claude 3.7 Sonnet, 3.5 Haiku."""
from __future__ import annotations

import time
from typing import Any, Dict, Optional
from .base import AdapterError, BaseAdapter


class AnthropicAdapter(BaseAdapter):
    provider_id = "anthropic"
    display_name = "Anthropic"
    group = "Proprietary"
    env_key = "ANTHROPIC_API_KEY"
    base_url = "https://api.anthropic.com/v1"
    modalities = ["text", "image"]
    tasks = ["chat", "qa", "translation", "code", "summarise", "image_understanding"]

    def default_models(self):
        return [
            {
                "id": "claude-3-5-haiku-latest",
                "name": "Claude 3.5 Haiku",
                "tasks": ["chat", "qa", "translation", "code", "summarise", "image_understanding"],
                "modalities": ["text", "image"],
                "input_cost_per_1m": 0.80,
                "output_cost_per_1m": 4.00,
                "speed_score": 91,
            },
            {
                "id": "claude-3-7-sonnet-latest",
                "name": "Claude 3.7 Sonnet",
                "tasks": ["chat", "qa", "translation", "code", "summarise", "image_understanding"],
                "modalities": ["text", "image"],
                "input_cost_per_1m": 3.00,
                "output_cost_per_1m": 15.00,
                "speed_score": 82,
            },
        ]

    async def run(self, task: str, model: str, prompt: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.is_configured:
            raise AdapterError("not_configured", "Anthropic API key is not configured.", 400)
        opts = options or {}
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "max_tokens": opts.get("max_tokens", 1024),
            "messages": [{"role": "user", "content": prompt}],
        }
        t0 = time.perf_counter()
        data = await self._post_json(f"{self.base_url}/messages", headers, payload)
        latency_ms = int((time.perf_counter() - t0) * 1000)
        blocks = data.get("content", [])
        text = "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text")
        usage = data.get("usage", {})
        return self._build_response(
            task=task,
            model=model,
            output_text=text,
            latency_ms=latency_ms,
            input_tokens=int(usage.get("input_tokens", 0)),
            output_tokens=int(usage.get("output_tokens", 0)),
        )
