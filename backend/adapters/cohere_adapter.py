"""Cohere adapter — Command R / Command R+."""
from __future__ import annotations

import time
from typing import Any, Dict, Optional
from .base import AdapterError, BaseAdapter


class CohereAdapter(BaseAdapter):
    provider_id = "cohere"
    display_name = "Cohere"
    group = "Proprietary"
    env_key = "COHERE_API_KEY"
    base_url = "https://api.cohere.com/v2"
    modalities = ["text"]
    tasks = ["chat", "qa", "translation", "code", "summarise"]

    def default_models(self):
        return [
            {
                "id": "command-r",
                "name": "Command R",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 0.15,
                "output_cost_per_1m": 0.60,
                "speed_score": 88,
            },
            {
                "id": "command-r-plus",
                "name": "Command R+",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 2.50,
                "output_cost_per_1m": 10.00,
                "speed_score": 78,
            },
        ]

    async def run(self, task: str, model: str, prompt: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.is_configured:
            raise AdapterError("not_configured", "Cohere API key is not configured.", 400)
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {"model": model, "messages": [{"role": "user", "content": prompt}]}
        t0 = time.perf_counter()
        data = await self._post_json(f"{self.base_url}/chat", headers, payload)
        latency_ms = int((time.perf_counter() - t0) * 1000)
        content = data.get("message", {}).get("content", [])
        text = content[0].get("text", "") if content else ""
        tokens = data.get("usage", {}).get("tokens", {})
        return self._build_response(
            task=task,
            model=model,
            output_text=text,
            latency_ms=latency_ms,
            input_tokens=int(tokens.get("input_tokens", 0)),
            output_tokens=int(tokens.get("output_tokens", 0)),
        )
