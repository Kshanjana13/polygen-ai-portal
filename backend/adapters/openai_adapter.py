"""OpenAI adapter — GPT-4o, o3-mini, Whisper, TTS-1, DALL-E 3."""
from .openai_compat import OpenAICompatibleAdapter


class OpenAIAdapter(OpenAICompatibleAdapter):
    provider_id = "openai"
    display_name = "OpenAI"
    group = "Proprietary"
    env_key = "OPENAI_API_KEY"
    base_url = "https://api.openai.com/v1"
    modalities = ["text", "audio", "image"]
    tasks = ["chat", "qa", "translation", "code", "summarise", "stt", "tts", "image_understanding", "image_generation"]

    def default_models(self):
        return [
            {
                "id": "gpt-4o-mini",
                "name": "GPT-4o mini",
                "tasks": ["chat", "qa", "translation", "code", "summarise", "image_understanding"],
                "modalities": ["text", "image"],
                "input_cost_per_1m": 0.15,
                "output_cost_per_1m": 0.60,
                "speed_score": 92,
            },
            {
                "id": "gpt-4o",
                "name": "GPT-4o",
                "tasks": ["chat", "qa", "translation", "code", "summarise", "image_understanding"],
                "modalities": ["text", "image"],
                "input_cost_per_1m": 2.50,
                "output_cost_per_1m": 10.00,
                "speed_score": 84,
            },
            {
                "id": "whisper-1",
                "name": "Whisper 1",
                "tasks": ["stt"],
                "modalities": ["audio"],
                "cost_per_unit": 0.006,
                "speed_score": 85,
            },
            {
                "id": "tts-1",
                "name": "TTS-1",
                "tasks": ["tts"],
                "modalities": ["audio"],
                "cost_per_unit": 0.000015,
                "speed_score": 88,
            },
            {
                "id": "dall-e-3",
                "name": "DALL·E 3",
                "tasks": ["image_generation"],
                "modalities": ["image"],
                "cost_per_unit": 0.04,
                "speed_score": 68,
            },
        ]
