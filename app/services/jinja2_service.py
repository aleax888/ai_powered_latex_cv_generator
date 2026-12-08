from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from errors.error_boundary import ErrorBoundary


class Jinja2Service:
    """Servicio Jinja2 con delimitadores << >> para el pipeline del CV."""

    _env: Environment | None = None

    @staticmethod
    def _latex_escape(value: object) -> str:
        replacements = {
            "\\": r"\textbackslash{}",
            "&": r"\&",
            "%": r"\%",
            "$": r"\$",
            "#": r"\#",
            "_": r"\_",
            "{": r"\{",
            "}": r"\}",
            "~": r"\textasciitilde{}",
            "^": r"\textasciicircum{}",
        }
        text = "" if value is None else str(value)
        return "".join(replacements.get(char, char) for char in text)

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
            cls._env.filters["latex_escape"] = cls._latex_escape
        return cls._env

    @classmethod
    def render(cls, template_dir: Path, template_file: str, variables: dict) -> str | None:
        """Renderiza una plantilla con las variables proporcionadas."""
        with ErrorBoundary(f"No se pudo renderizar '{template_file}' (dir: '{template_dir}')"):
            env = cls._get_env(template_dir)
            return env.get_template(template_file).render(**variables)
        return None

    @staticmethod
    def save(content: str, output_dir: Path, output_file: str) -> Path | None:
        """Guarda el contenido renderizado; crea el directorio si no existe."""
        output_path = output_dir / output_file
        with ErrorBoundary(f"No se pudo guardar el archivo '{output_path}'"):
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path.write_text(content, encoding="utf-8")
            return output_path
        return None

    @classmethod
    def render_and_save(
        cls,
        template_dir: Path,
        template_file: str,
        variables: dict,
        output_dir: Path,
        output_file: str,
    ) -> Path | None:
        """Renderiza y guarda en un solo paso — método principal del pipeline."""
        content = cls.render(template_dir, template_file, variables)
        if content is None:
            return None
        return cls.save(content, output_dir, output_file)
