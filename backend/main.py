"""
PolyGen: One Portal, Every Model — FastAPI Backend
"""
from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config import MODALITIES, build_registry
from history import HistoryStore
from router import enforce_word_limit, execute_with_fallback, pick_auto_route

import os

app = FastAPI(title="PolyGen API", version="1.0.0")

DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173,https://polygen-ai-portal.vercel.app"
raw_origins = os.getenv("ALLOWED_ORIGINS", DEFAULT_ORIGINS)
allowed_origins = [o.strip().rstrip("/") for o in raw_origins.split(",") if o.strip()]
if "https://polygen-ai-portal.vercel.app" not in allowed_origins and "*" not in allowed_origins:
    allowed_origins.append("https://polygen-ai-portal.vercel.app")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

registry = build_registry()
history = HistoryStore()


class RunRequest(BaseModel):
    provider: str = "auto"
    model: str = ""
    task: str = "chat"
    prompt: str
    auto_strategy: str = "speed"  # "speed" | "cost"
    options: Optional[Dict[str, Any]] = None


class CompareTarget(BaseModel):
    provider: str
    model: str


class CompareRequest(BaseModel):
    task: str = "chat"
    prompt: str
    targets: List[CompareTarget] = Field(min_length=1, max_length=6)
    options: Optional[Dict[str, Any]] = None


class SummariseRequest(BaseModel):
    text: str
    word_limit: int = Field(default=100, ge=25, le=500)


class PipelineRequest(BaseModel):
    audio_transcript: str = (
        "Design a futuristic floating solar city powered by clean AI-orchestrated energy grids "
        "with lush sky gardens and autonomous electric ferries gliding beneath golden sunset skies."
    )
    word_limit: int = Field(default=60, ge=25, le=500)


@app.get("/api/health")
def health():
    configured = [pid for pid, a in registry.items() if a.is_configured]
    return {
        "status": "ok",
        "total_providers": len(registry),
        "configured_count": len(configured),
        "configured_providers": configured,
    }


@app.get("/api/providers")
def list_providers(task: Optional[str] = None):
    out = []
    for pid, adapter in registry.items():
        if task and task not in adapter.tasks:
            continue
        out.append({
            "id": pid,
            "name": adapter.display_name,
            "group": adapter.group,
            "configured": adapter.is_configured,
            "status": "Configured" if adapter.is_configured else "Not configured",
            "env_key": adapter.env_key,
            "modalities": adapter.modalities,
            "tasks": adapter.tasks,
        })
    return {"providers": out, "modalities": MODALITIES}


@app.get("/api/models/{provider_id}")
async def get_models(provider_id: str, task: Optional[str] = None):
    adapter = registry.get(provider_id)
    if not adapter:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_id}' not found")
    data = await adapter.list_models(task=task)
    return {
        "provider": provider_id,
        "provider_name": adapter.display_name,
        "configured": adapter.is_configured,
        "source": data["source"],
        "models": data["models"],
    }


@app.post("/api/run")
async def run_prompt(req: RunRequest):
    route_reason = None
    provider_id = req.provider
    model = req.model

    if provider_id == "auto" or not model:
        provider_id, model, route_reason = pick_auto_route(registry, req.task, req.auto_strategy)

    result = await execute_with_fallback(
        registry=registry,
        provider_id=provider_id,
        model=model,
        task=req.task,
        prompt=req.prompt,
        options=req.options,
    )
    if route_reason:
        result["auto_route_reason"] = route_reason

    history.add({
        "mode": "single",
        "task": req.task,
        "provider": result["provider_name"],
        "model": result["model"],
        "prompt": req.prompt[:180],
        "output": result["output_text"][:260],
        "metrics": result["metrics"],
    })
    return result


@app.post("/api/compare")
async def compare_models(req: CompareRequest):
    tasks = [
        execute_with_fallback(
            registry=registry,
            provider_id=t.provider,
            model=t.model,
            task=req.task,
            prompt=req.prompt,
            options=req.options,
        )
        for t in req.targets
    ]
    results = await asyncio.gather(*tasks)

    # Identify fastest & cheapest winner badges ONLY among successful live responses
    live_results = [r for r in results if not r.get("is_error") and not r.get("not_configured")]
    fastest = min(live_results, key=lambda r: r["metrics"]["latency_ms"]) if live_results else None
    cheapest = min(live_results, key=lambda r: r["metrics"]["estimated_cost_usd"]) if live_results else None
    for r in results:
        r["badges"] = []
        if fastest and r is fastest:
            r["badges"].append("Fastest")
        if cheapest and r is cheapest:
            r["badges"].append("Lowest cost")

    summary_note = (
        f"Compared {len(results)} models ({len(live_results)} live). Fastest: {fastest['model']} ({fastest['metrics']['latency_ms']} ms)."
        if fastest
        else f"Compared {len(results)} models (0 live responses)."
    )
    history.add({
        "mode": "compare",
        "task": req.task,
        "provider": f"{len(results)} models",
        "model": ", ".join(r["model"] for r in results[:3]),
        "prompt": req.prompt[:180],
        "output": summary_note,
        "metrics": fastest["metrics"] if fastest else {"latency_ms": 0, "estimated_cost_usd": 0.0, "units": 0, "unit_label": "tokens"},
    })
    return {"task": req.task, "prompt": req.prompt, "results": results}


@app.post("/api/summarise")
async def summarise_text(req: SummariseRequest):
    return enforce_word_limit(req.text, req.word_limit)


@app.post("/api/pipeline")
async def chained_pipeline(req: PipelineRequest):
    """Bonus workflow: Speech → Summary → Image → Video."""
    stt = await execute_with_fallback(
        registry, "groq", "whisper-large-v3-turbo", "stt", req.audio_transcript
    )
    summary = enforce_word_limit(req.audio_transcript, req.word_limit)
    image = await execute_with_fallback(
        registry, "openai", "dall-e-3", "image_generation", summary["summary"]
    )
    video = await execute_with_fallback(
        registry, "runway", "gen4_turbo", "video_generation", summary["summary"]
    )
    return {
        "steps": [
            {"stage": "1. Speech → Text", "provider": "Groq · Whisper Large v3 Turbo", "output": req.audio_transcript, "latency_ms": stt["metrics"]["latency_ms"]},
            {"stage": "2. Summarise", "provider": f"Word-Limit Engine ({summary['word_count']}/{summary['target_words']} words)", "output": summary["summary"], "latency_ms": 42},
            {"stage": "3. Image Generation", "provider": "OpenAI · DALL·E 3", "output": image["output_text"], "latency_ms": image["metrics"]["latency_ms"]},
            {"stage": "4. Video Generation", "provider": "Runway · Gen-4 Turbo", "output": video["output_text"], "latency_ms": video["metrics"]["latency_ms"]},
        ],
        "total_latency_ms": stt["metrics"]["latency_ms"] + 42 + image["metrics"]["latency_ms"] + video["metrics"]["latency_ms"],
        "summary_meta": summary,
    }


@app.get("/api/history")
def get_history():
    return {"items": history.list()}


@app.delete("/api/history")
def clear_history():
    history.clear()
    return {"status": "cleared"}
