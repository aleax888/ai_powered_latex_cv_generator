from ollama import Client

from config import config
from errors.error_boundary import AIServiceError, with_error_boundary


class AIService:
    """Optimiza textos del CV usando un modelo local via Ollama."""

    _client: Client | None = None

    @classmethod
    def _get_client(cls) -> Client:
        if cls._client is None:
            cls._client = Client(host=config.ollama_host)
        return cls._client

    @classmethod
    @with_error_boundary(
        "Fallo al optimizar el texto con el modelo de IA",
        raise_as=AIServiceError,
    )
    def optimize(cls, prompt: str) -> str:
        response = cls._get_client().chat(
            model=config.ollama_model,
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
                "top_k": 40,
                "repeat_penalty": 1.1,
                "num_ctx": 64000,
            },
        )

        content = (response.message.content or "").strip()
        if not content:
            raise AIServiceError("El modelo devolvió una respuesta vacía")

        return content
