from ollama import Client

# Modelo a usar en Ollama — cambiar según lo disponible localmente
OLLAMA_MODEL = "gemma4"
OLLAMA_HOST = "http://localhost:11434"

# Prompt de sistema con las reglas editoriales del CV
SYSTEM_PROMPT = """You are a professional CV editor specialized in tailoring resumes to specific job offers.
Your task is to rewrite a single CV text field to better match a job offer.

Rules:
- Keep the original meaning and facts — never invent, exaggerate, or remove real information
- Use strong action verbs and quantify achievements when the original already implies a number
- Be concise: CVs have limited space, every word must earn its place
- Mirror keywords and terminology from the job offer naturally, without keyword stuffing
- Write in the same language as the original text
- Return ONLY the rewritten text, no explanations, no quotes, no preamble
"""

# Texto de la oferta laboral — por ahora hardcodeado
JOB_OFFER = """
🚀 Hiring Flutter Developers (Remote)
We're looking for Flutter Developers to join our team on a remote basis. Both monthly and hourly arrangements are available, with monthly preferred.
Requirements:
✅ Strong Flutter experience
✅ Good understanding of APIs and state management
✅ Ability to work independently
✅ Good communication skills
"""


class AIService:
    """Optimiza textos del CV usando un modelo local via Ollama."""

    _client: Client | None = None

    @classmethod
    def _get_client(cls) -> Client:
        if cls._client is None:
            cls._client = Client(host=OLLAMA_HOST)
        return cls._client

    @classmethod
    def optimize(cls, instructions: str, value: str) -> str:
        """
        Recibe la key y el valor de un campo del CV y devuelve el texto optimizado.

        Args:
            instructions: Instrucciones especificas para optimizar el value.
            value:        Texto original del campo.

        Returns:
            Texto optimizado listo para pasar a Jinja2.
        """
        user_prompt = f"""Job offer:
{JOB_OFFER.strip()}

Instructions for optimize the field: "{instructions}"
Original text: {value}

Rewrite the text for this CV field to better match the job offer."""

        response = cls._get_client().chat(
            model=OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.message.content.strip()
