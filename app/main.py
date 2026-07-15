import time

from pathlib import Path

from config import config
from services.data_service import DataService
from services.jinja2_service import Jinja2Service

SECTIONS = [
    "personal_info",
    "summary",
    "experience",
    "skills",
    "education",
    "writing",
]


def process_section(section: str) -> Path:
    data = DataService.load(
        config.data_dir / f"{section}.json",
        config.template_dir,
    )

    Jinja2Service.render_and_save(
        template_dir=config.template_dir,
        template_file=f"{section}.template.tex",
        variables=data,
        output_dir=config.output_dir,
        output_file=f"{section}.tex",
    )

    return (config.output_dir / f"{section}.tex").resolve()


if __name__ == "__main__":
    start_time = time.perf_counter()

    for section in SECTIONS:
        output_path = process_section(section)
        print(f"  ✓ {output_path}")

    elapsed_time = time.perf_counter() - start_time
    print(f"\n{len(SECTIONS)} secciones generadas en {elapsed_time:.3f} s")
