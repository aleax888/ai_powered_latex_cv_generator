import json
import time
from pathlib import Path

from services.ai_service import AIService
from services.data_service import DataService
from services.jinja2_service import Jinja2Service

APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent

TEMPLATE_DIR = PROJECT_DIR / "templates"
PROMPT_DIR = PROJECT_DIR / "prompts"
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "latex/sections"

SECTIONS = [
    # "personal_info",
    "summary",
    "experience",
    # "skills",
    # "education",
    # "writing",
]


def process_section(section: str) -> Path:
    raw_data = DataService.load(
        DATA_DIR / f"{section}.json",
        TEMPLATE_DIR,
    )

    job_offer = Path(PROMPT_DIR / "job_offer.txt").read_text(encoding="utf-8")

    prompt = Jinja2Service.render(
        template_dir=PROMPT_DIR,
        template_file=f"{section}.prompt.md",
        variables={"data": json.dumps(raw_data), "job_offer": job_offer},
    )

    data = AIService.optimize(prompt)

    Jinja2Service.render_and_save(
        template_dir=TEMPLATE_DIR,
        template_file=f"{section}.template.tex",
        variables=json.loads(data),
        output_dir=OUTPUT_DIR,
        output_file=f"{section}.tex",
    )

    return (OUTPUT_DIR / f"{section}.tex").resolve()


if __name__ == "__main__":
    start_time = time.perf_counter()

    for section in SECTIONS:
        output_path = process_section(section)
        print(f"  ✓ {output_path}")

    elapsed_time = time.perf_counter() - start_time
    print(f"\n{len(SECTIONS)} secciones generadas en {elapsed_time:.3f} s")
