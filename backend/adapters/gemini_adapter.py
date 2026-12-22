"""Google Gemini adapter — Gemini 2.5 Flash/Pro, native video & image understanding."""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional
import httpx
from .base import AdapterError, BaseAdapter


class GeminiAdapter(BaseAdapter):
    provider_id = "gemini"
    display_name = "Google Gemini"
    group = "Proprietary"
    env_key = "GEMINI_API_KEY"
    base_url = "https://generativelanguage.googleapis.com/v1beta"
    modalities = ["text", "audio", "image", "video"]
    tasks = ["chat", "qa", "translation", "code", "summarise", "image_understanding", "video_summary"]

    def default_models(self):
        return [
            {
                "id": "gemini-3.5-flash-lite",
                "name": "Gemini 3.5 Flash-Lite",
                "tasks": ["chat", "qa", "translation", "code", "summarise", "image_understanding", "video_summary"],
                "modalities": ["text", "image", "video"],
                "input_cost_per_1m": 0.10,
                "output_cost_per_1m": 0.40,
                "speed_score": 98,
            },
            {
                "id": "gemini-2.5-pro",
                "name": "Gemini 2.5 Pro",
                "tasks": ["chat", "qa", "translation", "code", "summarise", "image_understanding", "video_summary"],
                "modalities": ["text", "image", "video"],
                "input_cost_per_1m": 1.25,
                "output_cost_per_1m": 10.00,
                "speed_score": 82,
            },
        ]

    async def _fetch_models_live(self) -> List[Dict[str, Any]]:
        url = f"{self.base_url}/models?key={self.api_key}"
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url)
            if resp.status_code != 200:
                return []
            items = resp.json().get("models", [])
        defaults = {m["id"]: m for m in self.default_models()}
        out: List[Dict[str, Any]] = []
        for it in items:
            raw_name = it.get("name", "")
            mid = raw_name.replace("models/", "")
            if "generateContent" not in it.get("supportedGenerationMethods", []):
                continue
            if mid in defaults:
                out.append(defaults[mid])
            elif "gemini" in mid:
                out.append({
                    "id": mid,
                    "name": it.get("displayName", mid),
                    "tasks": self.tasks,
                    "modalities": self.modalities,
                    "input_cost_per_1m": 0.15,
                    "output_cost_per_1m": 0.60,
                    "speed_score": 88,
                })
        return out[:25]

    async def run(self, task: str, model: str, prompt: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not self.is_configured:
            raise AdapterError("not_configured", "Google Gemini API key is not configured.", 400)
        opts = options or {}
        url = f"{self.base_url}/models/{model}:generateContent?key={self.api_key}"

        system_prompts = {
            "chat": "You are a helpful, concise, accurate AI assistant inside PolyGen.",
            "qa": "Answer the user's question directly, accurately, and concisely.",
            "translation": "Translate the user's text faithfully and naturally. Return only the translation unless asked otherwise.",
            "code": "You are a senior software engineer. Provide clean, well-commented code and brief explanations.",
            "summarise": "Summarise the input clearly and concisely.",
            "image_understanding": "Describe and analyze the provided image clearly and accurately.",
            "video_summary": "Summarise the video clip clearly based on the provided transcript, description, or sampled frames.",
        }
        sys_text = system_prompts.get(task, "You are a helpful AI assistant inside PolyGen.")
        parts: List[Dict[str, Any]] = [{"text": f"{sys_text}\n\n{prompt}"}]

        # Support inline base64 image data URL for image_understanding
        image_data_url = opts.get("image_data_url")
        if image_data_url and "," in image_data_url and task == "image_understanding":
            header, b64_data = image_data_url.split(",", 1)
            mime_type = "image/png"
            if ";" in header and ":" in header:
                mime_type = header.split(":", 1)[1].split(";", 1)[0]
            parts.append({"inline_data": {"mime_type": mime_type, "data": b64_data}})

        payload = {"contents": [{"parts": parts}]}
        t0 = time.perf_counter()
        data = await self._post_json(url, {"Content-Type": "application/json"}, payload)
        latency_ms = int((time.perf_counter() - t0) * 1000)
        candidates = data.get("candidates", [])
        text = ""
        if candidates:
            res_parts = candidates[0].get("content", {}).get("parts", [])
            text = "\n".join(p.get("text", "") for p in res_parts)
        meta = data.get("usageMetadata", {})
        return self._build_response(
            task=task,
            model=model,
            output_text=text,
            latency_ms=latency_ms,
            input_tokens=int(meta.get("promptTokenCount", 0)),
            output_tokens=int(meta.get("candidatesTokenCount", 0)),
        )
