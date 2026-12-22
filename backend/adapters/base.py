"""
Base abstract adapter interface for PolyGen.
Every provider lives in a single file under adapters/ and implements BaseAdapter.
"""
from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import httpx


class AdapterError(Exception):
    """Structured error raised by provider adapters."""
    def __init__(self, code: str, message: str, status_code: int = 500, retryable: bool = False):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.retryable = retryable


class BaseAdapter(ABC):
    provider_id: str = ""
    display_name: str = ""
    group: str = ""
    env_key: str = ""
    base_url: str = ""
    modalities: List[str] = []
    tasks: List[str] = []

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = (api_key or "").strip()

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def default_models(self) -> List[Dict[str, Any]]:
        """Fallback catalog used when live API model listing is unavailable or key is missing."""
        return []

    async def list_models(self, task: Optional[str] = None) -> Dict[str, Any]:
        """Fetch models from provider API where possible, else return curated defaults."""
        if not self.is_configured:
            models = self.default_models()
            if task:
                models = [m for m in models if task in m.get("tasks", [])]
            return {"source": "catalog", "models": models}
        try:
            models = await self._fetch_models_live()
            if not models:
                models = self.default_models()
                source = "catalog"
            else:
                source = "live_api"
        except Exception:
            models = self.default_models()
            source = "catalog"
        if task:
            models = [m for m in models if task in m.get("tasks", [])]
        return {"source": source, "models": models}

    async def _fetch_models_live(self) -> List[Dict[str, Any]]:
        return self.default_models()

    @abstractmethod
    async def run(
        self,
        task: str,
        model: str,
        prompt: str,
        options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute a task and return standardized output + metrics."""
        raise NotImplementedError

    def _estimate_cost(self, model: str, input_tokens: int, output_tokens: int, units: float = 0.0) -> float:
        """Estimate USD cost using default pricing table on the model entry."""
        for m in self.default_models():
            if m["id"] == model:
                in_rate = m.get("input_cost_per_1m", 0.0)
                out_rate = m.get("output_cost_per_1m", 0.0)
                unit_rate = m.get("cost_per_unit", 0.0)
                return round(
                    (input_tokens / 1_000_000) * in_rate
                    + (output_tokens / 1_000_000) * out_rate
                    + units * unit_rate,
                    6,
                )
        return round((input_tokens * 0.5 + output_tokens * 1.5) / 1_000_000, 6)

    async def _post_json(
        self,
        url: str,
        headers: Dict[str, str],
        payload: Dict[str, Any],
        timeout: float = 45.0,
    ) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=timeout) as client:
            try:
                resp = await client.post(url, headers=headers, json=payload)
            except httpx.TimeoutException as exc:
                raise AdapterError("timeout", f"{self.display_name} timed out after {timeout}s", 504, retryable=True) from exc
            except httpx.RequestError as exc:
                raise AdapterError("network_error", f"{self.display_name} network error: {exc}", 502, retryable=True) from exc

        if resp.status_code == 429:
            raise AdapterError("rate_limit", f"{self.display_name} rate limit reached (429)", 429, retryable=True)
        if resp.status_code in (401, 403):
            raise AdapterError("auth_error", f"{self.display_name} rejected API key ({resp.status_code})", resp.status_code, retryable=False)
        if resp.status_code >= 500:
            raise AdapterError("server_error", f"{self.display_name} server error ({resp.status_code})", resp.status_code, retryable=True)
        if resp.status_code >= 400:
            raise AdapterError("bad_request", f"{self.display_name} error ({resp.status_code}): {resp.text[:240]}", resp.status_code, retryable=False)
        return resp.json()

    def _build_response(
        self,
        *,
        task: str,
        model: str,
        output_text: str,
        latency_ms: int,
        input_tokens: int = 0,
        output_tokens: int = 0,
        units: float = 0.0,
        unit_label: str = "tokens",
        media_url: Optional[str] = None,
        media_type: Optional[str] = None,
        raw: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        cost = self._estimate_cost(model, input_tokens, output_tokens, units)
        return {
            "provider": self.provider_id,
            "provider_name": self.display_name,
            "model": model,
            "task": task,
            "output_text": output_text,
            "word_count": len(output_text.split()) if output_text else 0,
            "media_url": media_url,
            "media_type": media_type,
            "metrics": {
                "latency_ms": latency_ms,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens,
                "units": units if units else (input_tokens + output_tokens),
                "unit_label": unit_label,
                "estimated_cost_usd": cost,
            },
            "raw": raw or {},
        }
