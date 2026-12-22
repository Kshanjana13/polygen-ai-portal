"""xAI adapter — Grok models."""
from .openai_compat import OpenAICompatibleAdapter


class XAIAdapter(OpenAICompatibleAdapter):
    provider_id = "xai"
    display_name = "xAI"
    group = "Proprietary"
    env_key = "XAI_API_KEY"
    base_url = "https://api.x.ai/v1"
    modalities = ["text", "image"]
    tasks = ["chat", "qa", "translation", "code", "summarise", "image_understanding"]

    def default_models(self):
        return [
            {
                "id": "grok-2-latest",
                "name": "Grok 2",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 2.00,
                "output_cost_per_1m": 10.00,
                "speed_score": 86,
            },
            {
                "id": "grok-2-vision-latest",
                "name": "Grok 2 Vision",
                "tasks": ["image_understanding"],
                "modalities": ["image"],
                "input_cost_per_1m": 2.00,
                "output_cost_per_1m": 10.00,
                "speed_score": 82,
            },
        ]
