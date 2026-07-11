from pathlib import Path
from typing import Any, List
import json

from jinja2 import Environment
from scripts.date_formatter import DateFormatter
from scripts.jinja2_service import Jinja2Service

# Directorio de snippets relativo al directorio de templates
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
        if not isinstance(field, dict) or "_type" not in field:
            return field  # valor primitivo, se pasa tal cual

        handlers = {
            "raw": DataService._resolve_raw,
            "time_range": DataService._resolve_time_range,
            "date": DataService._resolve_date,
            "hyperlink": DataService._resolve_hyperlink,
            "inline_list": DataService._resolve_inline_list,
            "joined_list": DataService._resolve_joined_list,
            "joined_template_list": DataService._resolve_joined_template_list,
            "snippet_list": DataService._resolve_snippet_list,
        }

        handler = handlers.get(field["_type"])
        if handler is None:
            raise ValueError(f"Tipo desconocido: '{field['_type']}'")

        return handler(field, template_dir)

    # --- Handlers por tipo ---

    @staticmethod
    def _resolve_raw(field: dict, _: Path) -> str:
        return field["value"]

    @staticmethod
    def _resolve_time_range(field: dict, _: Path) -> str:
        """Formatea un rango de fechas con un patrón opcional."""
        template = " - " if "template" not in field else field["template"]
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
        return field["values"]

    @staticmethod
    def _resolve_joined_list(field: dict, _: Path) -> str:
        """Une una lista de valores con un separador configurable."""
        return field["separator"].join(field["values"])

    @staticmethod
    def _resolve_joined_template_list(field: dict, _: Path) -> str:
        """Renderiza cada item con un patrón Jinja2 simple y une con separador."""
        env = Environment(variable_start_string="<<", variable_end_string=">>")
        template = env.from_string(field["template"])
        return field["separator"].join(
            template.render(**item) for item in field["items"]
        )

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
