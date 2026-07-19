import json
from pathlib import Path
from typing import Any

from errors.error_boundary import ErrorBoundary
from services.data_validator import DataValidator
from services.field_resolver import FieldResolver


class DataService:
    """Carga un JSON de sección y resuelve cada campo al string listo para Jinja2."""

    @classmethod
    def load(cls, json_file: Path, template_dir: Path) -> dict | None:
        """Carga el JSON y resuelve todos sus campos."""

        data = cls._read_json(json_file)
        if data is None:
            return None
        return {
            key: FieldResolver.resolve(value, template_dir)
            for key, value in data.items()
        }

    @classmethod
    def _read_json(cls, json_file: Path) -> dict | None:
        """Lee y parsea el archivo."""

        data = None
        with ErrorBoundary(f"No se pudo leer o parsear '{json_file}'"):
            data = json.loads(json_file.read_text(encoding="utf-8"))
        return data if DataValidator.validate_json_object(data, json_file) else None
