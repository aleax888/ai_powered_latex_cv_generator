import time

from pathlib import Path

from config import config
from debug.debug_log import DebugLog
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
    DebugLog.increase_current_ident()
    data = DataService.load(
        config.data_dir / f"{section}.json",
        config.template_dir,
    )
    output = Jinja2Service.render_and_save(
        template_dir=config.template_dir,
        template_file=f"{section}.template.tex",
        variables=data,
        output_dir=config.output_dir,
        output_file=f"{section}.tex",
    )
    DebugLog.decrease_current_ident()
    return output.resolve()


if __name__ == "__main__":
    start_time = time.perf_counter()
    DebugLog.increase_current_ident()
    for section in SECTIONS:
        output_path = process_section(section)
        DebugLog.success(f"Section '{section.ljust(15)}' generated in: {output_path}")
    elapsed_time = time.perf_counter() - start_time
    DebugLog.decrease_current_ident()
    DebugLog.info(f"{len(SECTIONS)} sections generated in {elapsed_time:.3f} s")
