# PolyGen: One Portal, Every Model

**PolyGen** is a unified, production-grade AI gateway built for the 8-hour GenAI Hackathon. Pick any provider, any model, and any modality (**Text, Audio, Image, Video**) in one sleek portal — with side-by-side comparison, exact ±10% word-limit summarisation, smart cost/speed auto-routing, visible fallback handling, and a one-click **Speech → Summary → Image → Video** pipeline.

## Provider–Modality Support Table

| Group | Provider | Text | Audio | Image | Video | Env Variable |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| Free tier | **Groq** | ✅ | ✅ (STT) | — | — | `GROQ_API_KEY` |
| Proprietary | **OpenAI** | ✅ | ✅ (STT/TTS) | ✅ (Gen + Vision) | — | `OPENAI_API_KEY` |
| Proprietary | **Anthropic** | ✅ | — | ✅ (Vision) | — | `ANTHROPIC_API_KEY` |
| Proprietary | **Google Gemini** | ✅ | ✅ | ✅ (Vision) | ✅ (Summary) | `GEMINI_API_KEY` |
| Proprietary | **xAI** | ✅ | — | ✅ (Vision) | — | `XAI_API_KEY` |
| Proprietary | **Mistral** | ✅ | — | ✅ (Vision) | — | `MISTRAL_API_KEY` |
| Proprietary | **Cohere** | ✅ | — | — | — | `COHERE_API_KEY` |
| Proprietary | **DeepSeek** | ✅ | — | — | — | `DEEPSEEK_API_KEY` |
| Aggregators & media | **OpenRouter** | ✅ | — | ✅ (Vision) | — | `OPENROUTER_API_KEY` |
| Aggregators & media | **Hugging Face** | ✅ | — | ✅ (Gen) | — | `HUGGINGFACE_API_KEY` |
| Aggregators & media | **ElevenLabs** | — | ✅ (STT/TTS) | — | — | `ELEVENLABS_API_KEY` |
| Aggregators & media | **Runway** | — | — | — | ✅ (Gen) | `RUNWAY_API_KEY` |

> Unconfigured providers automatically display **"Not configured"** in the portal and never break the app.

## Quick Start

### 1. Backend (FastAPI)
```bash
cd backend
cp .env.example .env   # Add any API keys you have (keys stay strictly server-side)
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## Architecture Highlights
- **1-file Adapter Pattern**: Every provider lives in `backend/adapters/<provider>_adapter.py` implementing `BaseAdapter`. Adding a new provider takes **1 adapter file + 1 entry** in `backend/config.py`.
- **Smart Auto-Router (`router.py`)**: Automatically selects the optimal model by `speed` or `cost`, preferring live configured providers.
- **Strict Word-Limit Summariser**: Adjustable `25–500` words (default `100`), guaranteed within `±10%` with live word count badge.
- **Visible Fallback Handling**: Gracefully catches missing keys, 429 rate limits, and timeouts, switching to a fallback model with a clear amber status banner.
- **Bonus Chained Pipeline**: One-click `Speech → Summary → Image → Video` orchestration.
