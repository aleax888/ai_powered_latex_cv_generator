from debug.message_enum import MessageType


class DebugLog:
    """
    Clase de utilidad con métodos estáticos para imprimir mensajes de log
    en consola con íconos, colores y sangría configurable.
    """

    # Identificador de sangría activo
    _current_ident = 0

    @classmethod
    def increase_current_ident(cls) -> None:
        """Incrementa en 1 el identificador de sangría activo."""
        cls._current_ident += 1

    @classmethod
    def decrease_current_ident(cls) -> None:
        """Reduce en 1 el identificador de sangría activo, sin bajar de 0."""
        cls._current_ident = max(0, cls._current_ident - 1)

    @classmethod
    def reset_current_ident(cls) -> None:
        """Reinicia la sangría."""
        cls._current_ident = 0

    @staticmethod
    def _build_indent(ident: int | None = None) -> str:
        """Devuelve la sangría: 4 espacios por cada nivel."""
        ident = ident if ident else DebugLog._current_ident
        return " " * (ident * 4)

    @staticmethod
    def _log(message_type: MessageType, text: str, ident: int | None = None) -> None:
        indent = DebugLog._build_indent(ident)
        print(f"{indent}{message_type.icon()} {text}")

    @staticmethod
    def success(text: str, ident: int | None = None) -> None:
        DebugLog._log(MessageType.SUCCESS, text, ident)

    @staticmethod
    def error(text: str, ident: int | None = None) -> None:
        DebugLog._log(MessageType.ERROR, text, ident)

    @staticmethod
    def warning(text: str, ident: int | None = None) -> None:
        DebugLog._log(MessageType.WARNING, text, ident)

    @staticmethod
    def info(text: str, ident: int | None = None) -> None:
        DebugLog._log(MessageType.INFO, text, ident)