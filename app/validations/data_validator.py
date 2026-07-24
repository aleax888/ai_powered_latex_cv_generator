from __future__ import annotations

from pathlib import Path
from typing import Any

from debug.debug_log import DebugLog


class DataValidator:
    """Valida la estructura básica de los datos de una sección."""

    @staticmethod
    def validate_json_object(payload: Any, source: Path | None = None) -> bool:
        if payload is None or not isinstance(payload, dict):
            DebugLog.error(f"El contenido de '{source or 'datos'}' debe ser un objeto JSON")
            return False
        return True

    @staticmethod
    def validate_time_range(field: dict) -> bool:
        if "begin" not in field:
            DebugLog.error("El campo time_range requiere la propiedad 'begin'")
            return False
        return True

    @staticmethod
    def validate_date(field: dict) -> bool:
        if "date" not in field:
            DebugLog.error("El campo date requiere la propiedad 'date'")
            return False
        return True

    @staticmethod
    def validate_hyperlink(field: dict) -> bool:
        missing = [key for key in ("url", "text") if field.get(key) is None]
        if missing:
            DebugLog.error(f"El campo hyperlink requiere las propiedades: {', '.join(missing)}")
            return False
        return True
    
    @staticmethod
    def validate_snippet_list(field: dict) -> bool:
        if "_snippet" not in field or field["_snippet"] is None:
            DebugLog.error("El campo snippet_list requiere la propiedad '_snippet'")
            return False
        return True
