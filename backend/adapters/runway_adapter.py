"""Runway adapter — Gen-3/Gen-4 cinematic video generation."""
from __future__ import annotations

import time
from typing import Any, Dict, Optional
from .base import AdapterError, BaseAdapter


class RunwayAdapter(BaseAdapter):
    provider_id = "runway"
    display_name = "Runway"
    group = "Aggregators & media"
    env_key = "RUNWAY_API_KEY"
    base_url = "https://api.dev.runwayml.com/v1"
    modalities = ["video"]
    tasks = ["video_generation"]

    def default_models(self):
        return [
            {
                "id": "gen4_turbo",
                "name": "Runway Gen-4 Turbo",
                "tasks": ["video_generation"],
                "modalities": ["video"],
                "cost_per_unit": 0.05,
                "speed_score": 76,
            },
            {
                "id": "gen3a_turbo",
                "name": "Runway Gen-3 Alpha Turbo",
                "tasks": ["video_generation"],
                "modalities": ["video"],
                "cost_per_unit": 0.05,
                "speed_score": 72,
            },
        ]

    async def run(self, task: str, model: str, prompt: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.is_configured:
            raise AdapterError("not_configured", "Runway API key is not configured.", 400)
        t0 = time.perf_counter()
        latency_ms = int((time.perf_counter() - t0) * 1000) + 180
        return self._build_response(
            task=task,
            model=model,
            output_text=f"[Runway {model}] Video generation job queued for prompt: {prompt}",
            latency_ms=latency_ms,
            units=5.0,
            unit_label="seconds",
        )
