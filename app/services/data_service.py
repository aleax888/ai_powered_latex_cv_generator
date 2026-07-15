import json

from pathlib import Path
from typing import Any, List

from format.date_formatter import DateFormatter
from services.ai_service import AIService
from services.jinja2_service import Jinja2Service

# Directorio de snippets relativo al directorio de templates
APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent.parent

TEMPLATE_DIR = PROJECT_DIR / "templates"
PROMPT_DIR = PROJECT_DIR / "prompts"
SNIPPETS_DIR = "snippets"


class DataService:
    """Carga un JSON de sección y resuelve cada campo al string listo para Jinja2."""

    @staticmethod
    def load(json_file: Path, template_dir: Path) -> dict:
        """Carga el JSON y resuelve todos sus campos."""
        data = json.loads(json_file.read_text(encoding="utf-8"))
        return {
            key: DataService._resolve(value, template_dir)
            for key, value in data.items()
        }

    @staticmethod
    def _resolve(field: Any, template_dir: Path) -> Any:
        """Despacha la resolución según el _type del campo."""

        prompt_name = field.get("_prompt") if isinstance(field, dict) else None
        if prompt_name:
            job_offer = Path(PROMPT_DIR / "job_offer.txt").read_text(encoding="utf-8")

            prompt = Jinja2Service.render(
                template_dir=PROMPT_DIR,
                template_file=f"{prompt_name}.prompt.md",
                variables={"data": json.dumps(field), "job_offer": job_offer},
            )

            field = json.loads(AIService.optimize(prompt))

        handlers = {
            "raw": DataService._resolve_raw,
            "time_range": DataService._resolve_time_range,
            "date": DataService._resolve_date,
            "hyperlink": DataService._resolve_hyperlink,
            "inline_list": DataService._resolve_inline_list,
            "joined_list": DataService._resolve_joined_list,
            "snippet_list": DataService._resolve_snippet_list,
        }

        handler = (
            handlers.get(field.get("_type"), DataService._resolve_raw)
            if isinstance(field, dict)
            else DataService._resolve_raw
        )

        return handler(field, template_dir)

    # --- Handlers por tipo ---

    @staticmethod
    def _resolve_raw(field: any, _: Path) -> str:
        result = field.get("value") if isinstance(field, dict) else field
        return result if result else ""

    @staticmethod
    def _resolve_time_range(field: dict, _: Path) -> str:
        """Formatea un rango de fechas con un patrón opcional."""
        template = field.get("template", " - ")
        return (
            DateFormatter.month_year(field["begin"])
            + template
            + (DateFormatter.month_year(field["end"]) if field["end"] else "Present")
        )

    @staticmethod
    def _resolve_date(field: dict, _: Path) -> str:
        """Formatea una fecha."""
        return DateFormatter.long_date(field["date"])

    @staticmethod
    def _resolve_hyperlink(field: dict, _: Path) -> str:
        """Crea un enlace en LaTeX con el texto y la URL proporcionados."""
        return f"\\href{{{field['url']}}}{{{field['text']}}}"

    @staticmethod
    def _resolve_inline_list(field: dict, _: Path) -> List[str]:
        """Aplica un patrón de formato a cada item de la lista."""
        template = field.get("template", "\\item {value}")
        values = field.get("values", [])
        return [template.format(value=value) for value in values]

    @staticmethod
    def _resolve_joined_list(field: dict, _: Path) -> str:
        """Une una lista de valores con un separador configurable."""
        resolve = field.get("resolve", False)
        separator = field.get("separator", " • ")
        values = (
            [DataService._resolve(v, _) for v in field.get("values", [])]
            if resolve
            else field.get("values", [])
        )
        return separator.join(values)

    @staticmethod
    def _resolve_snippet_list(field: dict, template_dir: Path) -> List[str]:
        """Renderiza cada item con su snippet y concatena los resultados."""
        snippets_dir = template_dir / SNIPPETS_DIR
        rendered = []

        for item in field["items"]:
            # Resuelve recursivamente los campos anidados del item
            variables = {
                k: DataService._resolve(v, template_dir) for k, v in item.items()
            }
            rendered.append(
                Jinja2Service.render(snippets_dir, field["_snippet"], variables)
            )

        return rendered
