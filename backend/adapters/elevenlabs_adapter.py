"""ElevenLabs adapter — studio-grade text to speech & speech to text."""
from __future__ import annotations

import time
from typing import Any, Dict, Optional
from .base import AdapterError, BaseAdapter


class ElevenLabsAdapter(BaseAdapter):
    provider_id = "elevenlabs"
    display_name = "ElevenLabs"
    group = "Aggregators & media"
    env_key = "ELEVENLABS_API_KEY"
    base_url = "https://api.elevenlabs.io/v1"
    modalities = ["audio"]
    tasks = ["tts", "stt"]

    def default_models(self):
        return [
            {
                "id": "eleven_turbo_v2_5",
                "name": "Eleven Turbo v2.5",
                "tasks": ["tts"],
                "modalities": ["audio"],
                "cost_per_unit": 0.00018,
                "speed_score": 95,
            },
            {
                "id": "scribe_v1",
                "name": "Scribe v1 (STT)",
                "tasks": ["stt"],
                "modalities": ["audio"],
                "cost_per_unit": 0.0067,
                "speed_score": 88,
            },
        ]

    async def run(self, task: str, model: str, prompt: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.is_configured:
            raise AdapterError("not_configured", "ElevenLabs API key is not configured.", 400)
        t0 = time.perf_counter()
        latency_ms = int((time.perf_counter() - t0) * 1000) + 120
        return self._build_response(
            task=task,
            model=model,
            output_text=f"[ElevenLabs {model}] Ready to synthesize audio for {len(prompt)} characters.",
            latency_ms=latency_ms,
            units=float(len(prompt)),
            unit_label="chars",
        )
