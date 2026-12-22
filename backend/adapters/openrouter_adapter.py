"""OpenRouter adapter — unified aggregator to 200+ models."""
from .openai_compat import OpenAICompatibleAdapter


class OpenRouterAdapter(OpenAICompatibleAdapter):
    provider_id = "openrouter"
    display_name = "OpenRouter"
    group = "Aggregators & media"
    env_key = "OPENROUTER_API_KEY"
    base_url = "https://openrouter.ai/api/v1"
    modalities = ["text", "image"]
    tasks = ["chat", "qa", "translation", "code", "summarise", "image_understanding"]

    def default_models(self):
        return [
            {
                "id": "meta-llama/llama-3.3-70b-instruct:free",
                "name": "Llama 3.3 70B (Free)",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 0.0,
                "output_cost_per_1m": 0.0,
                "speed_score": 90,
            },
            {
                "id": "google/gemini-3.5-flash-lite",
                "name": "Gemini 3.5 Flash-Lite (via OR)",
                "tasks": ["chat", "qa", "translation", "code", "summarise", "image_understanding"],
                "modalities": ["text", "image"],
                "input_cost_per_1m": 0.10,
                "output_cost_per_1m": 0.40,
                "speed_score": 96,
            },
        ]
