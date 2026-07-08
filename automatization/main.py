import os
import time
from pathlib import Path

from scripts.data_service import DataService
from scripts.jinja2_service import Jinja2Service

BASE_DIR = Path(os.path.dirname(os.path.abspath(__file__)))

SECTIONS = [
    "personal_info",
    "summary",
    "experience",
    "skills",
    "education",
    "writing",
]

TEMPLATE_DIR = BASE_DIR / "templates"
DATA_DIR = BASE_DIR / "data"
# OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR = BASE_DIR / "../sections"


def process_section(section: str) -> Path:
    variables = DataService.load(
        DATA_DIR / f"{section}.json",
        TEMPLATE_DIR,
    )

    Jinja2Service.render_and_save(
        template_dir=TEMPLATE_DIR,
        template_file=f"{section}.template.tex",
        variables=variables,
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