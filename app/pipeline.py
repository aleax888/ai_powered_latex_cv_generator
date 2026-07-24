from pathlib import Path

from config import config
from debug.debug_log import DebugLog
from services.data_service import DataService
from services.jinja2_service import Jinja2Service


class BuildPipeline:
    """Orquesta la generación de una sección del CV."""

    @staticmethod
    def process_section(section: str) -> Path | None:
        DebugLog.increase_current_ident()
        try:
            data = DataService.load(
                config.data_dir / f"{section}.json",
                config.template_dir,
            )
            if data is None:
                return None

            output = Jinja2Service.render_and_save(
                template_dir=config.template_dir,
                template_file=f"{section}.template.tex",
                variables=data,
                output_dir=config.output_dir,
                output_file=f"{section}.tex",
            )
            if output is None:
                return None

            return output.resolve()

        finally:
            DebugLog.decrease_current_ident()
