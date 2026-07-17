import json
from pathlib import Path
from typing import Any, Callable, List

from config import config
from errors.error_boundary import DataResolutionError, error_boundary
from format.date_formatter import DateFormatter
from services.ai_service import AIService
from services.jinja2_service import Jinja2Service


class DataService:
    """Carga un JSON de sección y resuelve cada campo al string listo para Jinja2."""

    @staticmethod
    def load(json_file: Path, template_dir: Path) -> dict:
        """Carga el JSON y resuelve todos sus campos."""
        data = DataService._read_json(json_file)
        return {
            key: DataService._resolve_field(key, value, template_dir)
            for key, value in data.items()
        }

    # --- Puntos centrales de manejo de errores ---

    @staticmethod
    def _read_json(json_file: Path) -> dict:
        """Lee y parsea el archivo, controlando errores de IO y de formato."""
        with error_boundary(
            f"No se pudo leer o parsear '{json_file}'",
            raise_as=DataResolutionError,
            catch=(OSError, UnicodeDecodeError, json.JSONDecodeError),
        ):
            data = json.loads(json_file.read_text(encoding="utf-8"))

        if not isinstance(data, dict):
            raise DataResolutionError(
                f"'{json_file}' debe contener un objeto JSON en la raíz "
                f"(se obtuvo {type(data).__name__})"
            )
        return data

    @staticmethod
    def _resolve_field(key: str, value: Any, template_dir: Path) -> Any:
        """Resuelve un campo de nivel superior, controlando cualquier error interno.

        Aquí se atrapa cualquier excepción producida al resolver el campo
        (KeyError por datos faltantes, errores de Jinja2, de fechas, del
        AIService, JSON inválido devuelto por la IA, etc.), sin necesidad de
        un try/except en cada handler individual.
        """
        with error_boundary(
            f"Error al resolver el campo '{key}'",
            raise_as=DataResolutionError,
        ):
            return DataService._resolve(value, template_dir)

    # --- Resolución recursiva (sin try/except propio: todo sube al boundary) ---

    @staticmethod
    def _resolve(field: Any, template_dir: Path) -> Any:
        """Despacha la resolución según el _type del campo."""
        prompt_name = field.get("_prompt") if isinstance(field, dict) else None
        if prompt_name:
            field = DataService._resolve_prompt(field, prompt_name)

        handlers: dict[str, Callable[[Any, Path], Any]] = {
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

    @staticmethod
    def _resolve_prompt(field: dict, prompt_name: str) -> dict:
        """Optimiza un campo vía IA y parsea el JSON resultante."""
        job_offer = Path(config.job_offer_path).read_text(encoding="utf-8")
        prompt = Jinja2Service.render(
            template_dir=config.prompt_dir,
            template_file=f"{prompt_name}.prompt.md",
            variables={"data": json.dumps(field), "job_offer": job_offer},
        )
        return json.loads(AIService.optimize(prompt))

    # --- Handlers por tipo ---

    @staticmethod
    def _resolve_raw(field: Any, _: Path) -> str:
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
    def _resolve_joined_list(field: dict, template_dir: Path) -> str:
        """Une una lista de valores con un separador configurable."""
        resolve = field.get("resolve", False)
        separator = field.get("separator", " • ")
        values = (
            [DataService._resolve(v, template_dir) for v in field.get("values", [])]
            if resolve
            else field.get("values", [])
        )
        return separator.join(values)

    @staticmethod
    def _resolve_snippet_list(field: dict, template_dir: Path) -> List[str]:
        """Renderiza cada item con su snippet y concatena los resultados."""
        rendered = []
        for item in field["items"]:
            variables = {
                k: DataService._resolve(v, template_dir) for k, v in item.items()
            }
            rendered.append(
                Jinja2Service.render(config.snippets_dir, field["_snippet"], variables)
            )
        return rendered