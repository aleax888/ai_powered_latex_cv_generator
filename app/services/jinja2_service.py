from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from errors.error_boundary import TemplateRenderError, TemplateSaveError, error_boundary


class Jinja2Service:
    """Servicio Jinja2 con delimitadores << >> para el pipeline del CV."""

    _env: Environment | None = None

    @classmethod
    def _get_env(cls, template_dir: Path) -> Environment:
        """Crea o reutiliza el entorno según el directorio de plantillas."""
        if cls._env is None or cls._env.loader.searchpath[0] != str(template_dir):
            cls._env = Environment(
                loader=FileSystemLoader(template_dir),
                # Variables
                variable_start_string="<<",
                variable_end_string=">>",
                # Bloques
                block_start_string="<#",
                block_end_string="#>",
                # Comentarios
                comment_start_string="<##",
                comment_end_string="##>",
            )
        return cls._env

    @classmethod
    def render(cls, template_dir: Path, template_file: str, variables: dict) -> str:
        """Renderiza una plantilla con las variables proporcionadas."""
        with error_boundary(
            f"No se pudo renderizar '{template_file}' (dir: '{template_dir}')",
            raise_as=TemplateRenderError,
        ):
            env = cls._get_env(template_dir)
            return env.get_template(template_file).render(**variables)

    @staticmethod
    def save(content: str, output_dir: Path, output_file: str) -> Path:
        """Guarda el contenido renderizado; crea el directorio si no existe."""
        output_path = output_dir / output_file
        with error_boundary(
            f"No se pudo guardar el archivo '{output_path}'",
            raise_as=TemplateSaveError,
            catch=(OSError,),
        ):
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path.write_text(content, encoding="utf-8")
        return output_path

    @classmethod
    def render_and_save(
        cls,
        template_dir: Path,
        template_file: str,
        variables: dict,
        output_dir: Path,
        output_file: str,
    ) -> Path:
        """Renderiza y guarda en un solo paso — método principal del pipeline."""
        content = cls.render(template_dir, template_file, variables)
        return cls.save(content, output_dir, output_file)
