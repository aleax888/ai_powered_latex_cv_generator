from ollama import Client

# Modelo a usar en Ollama — cambiar según lo disponible localmente
OLLAMA_MODEL = "gemma4"
OLLAMA_HOST = "http://localhost:11434"


class AIService:
    """Optimiza textos del CV usando un modelo local via Ollama."""

    _client: Client | None = None

    @classmethod
    def _get_client(cls) -> Client:
        if cls._client is None:
            cls._client = Client(host=OLLAMA_HOST)
        return cls._client

    @classmethod
    def optimize(cls, prompt: str) -> str:
        response = cls._get_client().chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": prompt,
                }
            ],
            think="high",
            format="json",
            options={
                "temperature": 0.2,
                "top_p": 0.9,
                # "top_k": 40,
                # "repeat_penalty": 1.1,
                # "num_ctx": 64000,
            },
        )
        return response.message.content.strip()
