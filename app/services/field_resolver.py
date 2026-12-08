from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

from config import config
from debug.debug_log import DebugLog
from validations.data_validator import DataValidator
from format.date_formatter import DateFormatter
from services.ai_service import AIService
from services.jinja2_service import Jinja2Service


class FieldResolver:
    """Resuelve campos individuales de una sección del CV."""

    @classmethod
    def resolve(cls, field: Any, template_dir: Path) -> Any:
        selection_prompt_name = field.get("_selection_prompt") if isinstance(field, dict) else None
        if selection_prompt_name:
            field = cls._resolve_selection_prompt(field, selection_prompt_name)

        prompt_name = field.get("_prompt") if isinstance(field, dict) else None
        if prompt_name:
            field = cls._resolve_prompt(field, prompt_name)

        handlers: dict[str, Callable[[Any, Path], Any]] = {
            "raw": cls._resolve_raw,
            "time_range": cls._resolve_time_range,
            "date": cls._resolve_date,
            "hyperlink": cls._resolve_hyperlink,
            "inline_list": cls._resolve_inline_list,
            "joined_list": cls._resolve_joined_list,
            "snippet_list": cls._resolve_snippet_list,
        }

        if not isinstance(field, dict):
            return cls._resolve_raw(field, template_dir)

        handler = handlers.get(field.get("_type"), cls._resolve_raw)
        return handler(field, template_dir)

    @staticmethod
    def _resolve_prompt(field: dict, prompt_name: str) -> dict:
        job_offer = Path(config.job_offer_path).read_text(encoding="utf-8")
        prompt = Jinja2Service.render(
            template_dir=config.prompt_dir,
            template_file=f"{prompt_name}.prompt.md",
            variables={"data": json.dumps(field), "job_offer": job_offer},
        )
        return json.loads(AIService.optimize(prompt))

    @staticmethod
    def _resolve_selection_prompt(field: dict, prompt_name: str) -> dict:
        list_key = next(
            (key for key in ("items", "values") if isinstance(field.get(key), list)),
            None,
        )
        if list_key is None:
            DebugLog.error("El campo con _selection_prompt requiere una lista en 'items' o 'values'")
            return {key: value for key, value in field.items() if key != "_selection_prompt"}
        values = field[list_key]

        job_offer = Path(config.job_offer_path).read_text(encoding="utf-8")
        candidates = json.dumps(
            [{"index": index, "value": value} for index, value in enumerate(values)],
            ensure_ascii=False,
        )
        prompt = Jinja2Service.render(
            template_dir=config.prompt_dir,
            template_file=f"{prompt_name}.prompt.md",
            variables={"candidates": candidates, "job_offer": job_offer},
        )

        try:
            response = json.loads(AIService.optimize(prompt))
            selected_indices = response.get("selected_indices")
            valid = (
                isinstance(selected_indices, list)
                and len(selected_indices) <= 3
                and len(selected_indices) == min(3, len(values))
                and all(type(index) is int and 0 <= index < len(values) for index in selected_indices)
                and len(set(selected_indices)) == len(selected_indices)
            )
            if not valid:
                raise ValueError("selected_indices debe contener hasta tres índices únicos válidos")
        except (TypeError, ValueError, AttributeError) as error:
            DebugLog.error(f"La selección de experiencias no es válida: {error}")
            return {key: value for key, value in field.items() if key != "_selection_prompt"}

        selected_values = [values[index] for index in sorted(selected_indices)]
        return {
            **{key: value for key, value in field.items() if key != "_selection_prompt"},
            list_key: selected_values,
        }

    @staticmethod
    def _resolve_raw(field: Any, _: Path) -> str:
        result = field.get("value") if isinstance(field, dict) else field
        return result if result else ""

    @staticmethod
    def _resolve_time_range(field: dict, _: Path) -> str:
        if not DataValidator.validate_time_range(field):
            return ""
        template = field.get("template", " - ")
        return (
            DateFormatter.month_year(field["begin"])
            + template
            + (
                "Present"
                if field.get("end") is None
                else DateFormatter.month_year(field["end"])
            )
        )

    @staticmethod
    def _resolve_date(field: dict, _: Path) -> str:
        if not DataValidator.validate_date(field):
            return ""
        return DateFormatter.long_date(field["date"])

    @staticmethod
    def _resolve_hyperlink(field: dict, _: Path) -> str:
        if not DataValidator.validate_hyperlink(field):
            return ""
        return f"\\href{{{field['url']}}}{{{field['text']}}}"

    @staticmethod
    def _resolve_inline_list(field: dict, _: Path) -> list[str]:
        template = field.get("template", "\\item {value}")
        values = field.get("values", [])
        return [template.format(value=value) for value in values]

    @classmethod
    def _resolve_joined_list(cls, field: dict, template_dir: Path) -> str:
        resolve = field.get("resolve", False)
        separator = field.get("separator", " • ")
        values = (
            [cls.resolve(v, template_dir) for v in field.get("values", [])]
            if resolve
            else field.get("values", [])
        )
        return separator.join(values)

    @classmethod
    def _resolve_snippet_list(cls, field: dict, template_dir: Path) -> list[str]:
        if not DataValidator.validate_snippet_list(field):
            return []
        rendered = []
        for item in field.get("items", []):
            variables = {k: cls.resolve(v, template_dir) for k, v in item.items()}
            rendered.append(
                Jinja2Service.render(config.snippets_dir, field["_snippet"], variables)
            )
        return rendered
