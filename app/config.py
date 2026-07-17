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
        # Directories
        object.__setattr__(self, "template_dir", self.project_dir / os.getenv("TEMPLATE_DIR", "resources/templates"))
        object.__setattr__(self, "snippets_dir", self.project_dir / os.getenv("SNIPPETS_DIR", "resources/snippets"))
        object.__setattr__(self, "prompt_dir", self.project_dir / os.getenv("PROMPT_DIR", "resources/prompts"))
        object.__setattr__(self, "data_dir", self.project_dir / os.getenv("DATA_DIR", "resources/data"))
        object.__setattr__(self, "output_dir", self.project_dir / os.getenv("OUTPUT_DIR", "latex/sections"))
        object.__setattr__(self, "job_offer_path", self.project_dir / os.getenv("JOB_OFFER_PATH", "resources/job_offer.txt"))
        object.__setattr__(self, "build_history_dir", self.project_dir / os.getenv("BUILD_HISTORY_DIR", "resources/build_history"))
        # Ollama
        object.__setattr__(self, "ollama_model", os.getenv("OLLAMA_MODEL", "gemma4"))
        object.__setattr__(self, "ollama_host", os.getenv("OLLAMA_HOST", "http://localhost:11434"))


config = Config()