import time

from debug.debug_log import DebugLog
from pipeline import BuildPipeline

SECTIONS = [
    # "personal_info",
    "summary",
    # "experience",
    # "projects",
    # "skills",
    # "education",
    # "writing",
    # "ats_profile",
]


if __name__ == "__main__":
    start_time = time.perf_counter()
    DebugLog.increase_current_ident()
    for section in SECTIONS:
        DebugLog.info(f"Processing section '{section}'")
        output_path = BuildPipeline.process_section(section)
        if output_path is None:
            DebugLog.error(f"Section '{section}' was not generated")
        else:
            DebugLog.success(f"Section '{section}' generated in: {output_path}")
    elapsed_time = time.perf_counter() - start_time
    DebugLog.decrease_current_ident()
    DebugLog.info(f"{len(SECTIONS)} sections generated in {elapsed_time:.3f} s")
