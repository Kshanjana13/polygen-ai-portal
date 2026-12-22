"""DeepSeek adapter — DeepSeek Chat & Reasoner."""
from .openai_compat import OpenAICompatibleAdapter


class DeepSeekAdapter(OpenAICompatibleAdapter):
    provider_id = "deepseek"
    display_name = "DeepSeek"
    group = "Proprietary"
    env_key = "DEEPSEEK_API_KEY"
    base_url = "https://api.deepseek.com/v1"
    modalities = ["text"]
    tasks = ["chat", "qa", "translation", "code", "summarise"]

    def default_models(self):
        return [
            {
                "id": "deepseek-chat",
                "name": "DeepSeek Chat (V3)",
                "tasks": ["chat", "qa", "translation", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 0.27,
                "output_cost_per_1m": 1.10,
                "speed_score": 89,
            },
            {
                "id": "deepseek-reasoner",
                "name": "DeepSeek Reasoner (R1)",
                "tasks": ["chat", "qa", "code", "summarise"],
                "modalities": ["text"],
                "input_cost_per_1m": 0.55,
                "output_cost_per_1m": 2.19,
                "speed_score": 72,
            },
        ]
