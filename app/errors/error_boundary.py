from debug.debug_log import DebugLog


class ErrorBoundary:
    def __init__(
        self,
        message: str = "Unknown error occurred",
        *,
        raise_as: type[Exception] = RuntimeError,
        transform_exceptions: tuple[type[Exception], ...] = (),
    ):
        self.message = message
        self.raise_as = raise_as
        self.transform_exceptions = transform_exceptions

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        # No hubo excepción
        if exc_type is None:
            return False

        # Si es una excepción que queremos transformar y propagar
        if issubclass(exc_type, self.transform_exceptions):
            raise self.raise_as(f"{self.message}: {exc_value}") from exc_value

        # Cualquier otra excepción se suprime
        DebugLog.error(f"{self.message}: {exc_value}")
        return True
