import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from config import Config
from errors.error_boundary import DataResolutionError, error_boundary


class ErrorBoundaryTest(unittest.TestCase):
    def test_wraps_unexpected_exceptions_with_context(self):
        with self.assertRaises(DataResolutionError) as context:
            with error_boundary("No se pudo procesar", raise_as=DataResolutionError):
                raise ValueError("boom")

        self.assertIn("No se pudo procesar", str(context.exception))
        self.assertIsInstance(context.exception.__cause__, ValueError)

    def test_config_resolves_relative_paths_from_environment(self):
        with patch.dict(os.environ, {"TEMPLATE_DIR": "custom/templates"}, clear=False):
            config = Config()

        self.assertEqual(config.template_dir, config.project_dir / "custom/templates")


if __name__ == "__main__":
    unittest.main()
