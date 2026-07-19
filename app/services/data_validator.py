from __future__ import annotations

from pathlib import Path
from typing import Any

from debug.debug_log import DebugLog


class DataValidator:
    """Valida la estructura básica de los datos de una sección."""

    @staticmethod
    def validate_json_object(payload: Any, source: Path | None = None) -> dict | None:
        if payload is None and not isinstance(payload, dict):
            DebugLog.error(f"El contenido de '{source or 'datos'}' debe ser un objeto JSON")
            return None
        return payload