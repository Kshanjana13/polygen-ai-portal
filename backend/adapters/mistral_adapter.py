"""Mistral adapter — Mistral Small, Large, Pixtral."""
from .openai_compat import OpenAICompatibleAdapter


class MistralAdapter(OpenAICompatibleAdapter):
    provider_id = "mistral"
    display_name = "Mistral"
    group = "Proprietary"
    env_key = "MISTRAL_API_KEY"
    base_url = "https://api.mistral.ai/v1"
    modalities = ["text", "image"]
    tasks = ["chat", "qa", "translation", "code", "summarise", "image_understanding"]

    def default_models(self):
        return [
            {
                "id": "mistral-small-latest",
                "name": "Mistral Small",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 0.10,
                "output_cost_per_1m": 0.30,
                "speed_score": 93,
            },
            {
                "id": "mistral-large-latest",
                "name": "Mistral Large",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 2.00,
                "output_cost_per_1m": 6.00,
                "speed_score": 81,
            },
            {
                "id": "pixtral-12b-2409",
                "name": "Pixtral 12B",
                "tasks": ["image_understanding"],
                "modalities": ["image"],
                "input_cost_per_1m": 0.15,
                "output_cost_per_1m": 0.15,
                "speed_score": 87,
            },
        ]
