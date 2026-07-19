import os

from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


# Directorios base
APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent

# Cargar el .env
load_dotenv(PROJECT_DIR / ".env")


@dataclass(frozen=True)
class Config:
    app_dir: Path = APP_DIR
    project_dir: Path = PROJECT_DIR

    def __post_init__(self):
        object.__setattr__(self, "template_dir", self._resolve_path("TEMPLATE_DIR", "resources/templates"))
        object.__setattr__(self, "snippets_dir", self._resolve_path("SNIPPETS_DIR", "resources/snippets"))
        object.__setattr__(self, "prompt_dir", self._resolve_path("PROMPT_DIR", "resources/prompts"))
        object.__setattr__(self, "data_dir", self._resolve_path("DATA_DIR", "resources/data"))
        object.__setattr__(self, "output_dir", self._resolve_path("OUTPUT_DIR", "latex/sections"))
        object.__setattr__(self, "job_offer_path", self._resolve_path("JOB_OFFER_PATH", "resources/job_offer.txt"))
        object.__setattr__(self, "build_history_dir", self._resolve_path("BUILD_HISTORY_DIR", "resources/build_history"))
        object.__setattr__(self, "ollama_model", self._read_env("OLLAMA_MODEL", "gemma4"))
        object.__setattr__(self, "ollama_host", self._read_env("OLLAMA_HOST", "http://localhost:11434"))

    def _resolve_path(self, env_name: str, default: str) -> Path:
        raw_value = self._read_env(env_name, default)
        path = Path(raw_value)
        if not path.is_absolute():
            path = self.project_dir / path
        return path

    @staticmethod
    def _read_env(env_name: str, default: str) -> str:
        value = os.getenv(env_name)
        if value is None or not value.strip():
            return default
        return value


config = Config()