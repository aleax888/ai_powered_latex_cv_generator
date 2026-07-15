from datetime import datetime
from babel.dates import format_datetime


class DateFormatter:
    @staticmethod
    def _to_datetime(value: str | datetime) -> datetime:
        return value if isinstance(value, datetime) else datetime.fromisoformat(value)

    @staticmethod
    def short_date(value: str | datetime, locale: str = "en") -> str:
        return format_datetime(
            DateFormatter._to_datetime(value), "dd/MM/yyyy", locale=locale
        )

    @staticmethod
    def long_date(value: str | datetime, locale: str = "en") -> str:
        return format_datetime(
            DateFormatter._to_datetime(value), "d 'de' MMMM 'de' yyyy", locale=locale
        )

    @staticmethod
    def full_datetime(value: str | datetime, locale: str = "en") -> str:
        return format_datetime(
            DateFormatter._to_datetime(value),
            "EEEE d 'de' MMMM 'de' yyyy, HH:mm",
            locale=locale,
        )

    @staticmethod
    def month_year(value: str | datetime, locale: str = "en") -> str:
        return format_datetime(
            DateFormatter._to_datetime(value), "MMMM yyyy", locale=locale
        )
