from contextlib import contextmanager
from functools import wraps
from typing import Callable, Type, TypeVar

from debug.debug_log import DebugLog

F = TypeVar("F", bound=Callable)


class AIServiceError(Exception):
    """Error al comunicarse con el modelo de IA (Ollama)."""


class DataResolutionError(Exception):
    """Error al cargar o resolver los datos de una sección del CV."""


class TemplateError(Exception):
    """Error base del pipeline de plantillas Jinja2."""


class TemplateRenderError(TemplateError):
    """Error al renderizar una plantilla (sintaxis, variable faltante, etc.)."""


class TemplateSaveError(TemplateError):
    """Error al guardar en disco el contenido ya renderizado."""


@contextmanager
def error_boundary(
    message: str,
    *,
    raise_as: Type[Exception] = RuntimeError,
    catch: tuple[Type[Exception], ...] = (Exception,),
):
    """Centraliza un bloque try/except.

    - Si ya se lanzó una excepción de tipo `raise_as`, la deja pasar tal
      cual (evita re-envolver un error que ya viene "traducido").
    - Cualquier otra excepción de `catch` se registra con `DebugLog.error`
      y se relanza como `raise_as(mensaje)`, con la excepción original
      enlazada como causa (`__cause__`), así el traceback completo no se
      pierde.
    """
    try:
        yield
    except raise_as:
        raise
    except catch as err:
        DebugLog.error(f"{message}: {err}")
        raise raise_as(f"{message}: {err}") from err


def with_error_boundary(
    message: str,
    *,
    raise_as: Type[Exception] = RuntimeError,
    catch: tuple[Type[Exception], ...] = (Exception,),
) -> Callable[[F], F]:
    """Versión decorador de `error_boundary`, para envolver una función entera."""

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            with error_boundary(message, raise_as=raise_as, catch=catch):
                return func(*args, **kwargs)

        return wrapper

    return decorator
