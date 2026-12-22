"""Groq adapter — ultra-fast open models (Llama, Mixtral, Whisper)."""
from .openai_compat import OpenAICompatibleAdapter


class GroqAdapter(OpenAICompatibleAdapter):
    provider_id = "groq"
    display_name = "Groq"
    group = "Free tier"
    env_key = "GROQ_API_KEY"
    base_url = "https://api.groq.com/openai/v1"
    modalities = ["text", "audio"]
    tasks = ["chat", "qa", "translation", "code", "summarise", "stt"]

    def default_models(self):
        return [
            {
                "id": "llama-3.3-70b-versatile",
                "name": "Llama 3.3 70B Versatile",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 0.59,
                "output_cost_per_1m": 0.79,
                "speed_score": 98,
            },
            {
                "id": "llama-3.1-8b-instant",
                "name": "Llama 3.1 8B Instant",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 0.05,
                "output_cost_per_1m": 0.08,
                "speed_score": 100,
            },
            {
                "id": "whisper-large-v3-turbo",
                "name": "Whisper Large v3 Turbo",
                "tasks": ["stt"],
                "modalities": ["audio"],
                "cost_per_unit": 0.00067,
                "speed_score": 97,
            },
        ]
