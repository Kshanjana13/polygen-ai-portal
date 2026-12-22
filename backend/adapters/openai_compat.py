"""Shared helper for OpenAI-compatible chat/model APIs."""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional
import httpx
from .base import AdapterError, BaseAdapter


class OpenAICompatibleAdapter(BaseAdapter):
    chat_path: str = "/chat/completions"
    models_path: str = "/models"

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def _fetch_models_live(self) -> List[Dict[str, Any]]:
        url = f"{self.base_url.rstrip('/')}{self.models_path}"
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, headers=self._headers())
            if resp.status_code != 200:
                return []
            data = resp.json().get("data", [])
        defaults = {m["id"]: m for m in self.default_models()}
        result: List[Dict[str, Any]] = []
        for item in data[:40]:
            mid = item.get("id")
            if not mid:
                continue
            if mid in defaults:
                result.append(defaults[mid])
            else:
                result.append({
                    "id": mid,
                    "name": mid,
                    "tasks": self.tasks,
                    "modalities": self.modalities,
                    "input_cost_per_1m": 0.5,
                    "output_cost_per_1m": 1.5,
                    "speed_score": 80,
                })
        return result

    async def run(
        self,
        task: str,
        model: str,
        prompt: str,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not self.is_configured:
            raise AdapterError("not_configured", f"{self.display_name} API key is not configured.", 400)
        opts = options or {}
        system_prompt = opts.get("system_prompt") or self._system_prompt_for_task(task)
        messages: List[Dict[str, Any]] = [{"role": "system", "content": system_prompt}]
        if task == "image_understanding" and opts.get("image_data_url"):
            messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt or "Describe this image in detail."},
                    {"type": "image_url", "image_url": {"url": opts["image_data_url"]}},
                ],
            })
        else:
            messages.append({"role": "user", "content": prompt})

        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": opts.get("temperature", 0.4),
        }
        if opts.get("max_tokens"):
            payload["max_tokens"] = opts["max_tokens"]

        t0 = time.perf_counter()
        data = await self._post_json(
            f"{self.base_url.rstrip('/')}{self.chat_path}",
            self._headers(),
            payload,
        )
        latency_ms = int((time.perf_counter() - t0) * 1000)
        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        usage = data.get("usage", {})
        in_tok = int(usage.get("prompt_tokens", max(1, len(prompt) // 4)))
        out_tok = int(usage.get("completion_tokens", max(1, len(text) // 4)))
        return self._build_response(
            task=task,
            model=model,
            output_text=text,
            latency_ms=latency_ms,
            input_tokens=in_tok,
            output_tokens=out_tok,
            unit_label="tokens",
        )

    @staticmethod
    def _system_prompt_for_task(task: str) -> str:
        prompts = {
            "chat": "You are a helpful, concise, accurate AI assistant inside PolyGen.",
            "qa": "Answer the user's question directly, accurately, and concisely.",
            "translation": "Translate the user's text faithfully and naturally. Return only the translation unless asked otherwise.",
            "code": "You are a senior software engineer. Provide clean, well-commented code and brief explanations.",
            "summarise": "Summarise the input strictly within the requested word limit.",
            "image_understanding": "Describe and analyze the provided image clearly and accurately.",
            "video_summary": "Summarise the video clip based on its transcript and sampled frames.",
        }
        return prompts.get(task, "You are a helpful AI assistant inside PolyGen.")
