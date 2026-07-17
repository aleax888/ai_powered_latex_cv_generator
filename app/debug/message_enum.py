from enum import Enum


class MessageType(Enum):
    SUCCESS = ("✔", "\033[92m")
    ERROR   = ("✘", "\033[91m")
    WARNING = ("⚠", "\033[93m")
    INFO    = ("ℹ", "\033[94m")

    def character(self) -> str:
        return self.value[0]

    def color(self) -> str:
        return self.value[1]

    def icon(self) -> str:
        return f"{self.color()}{self.character()}\033[0m"
