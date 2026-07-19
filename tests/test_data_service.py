import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from services.data_service import DataService
import services.field_resolver as field_resolver_module


class DataServiceTest(unittest.TestCase):
    def test_load_can_use_injected_resolver(self):
        class FakeResolver:
            def resolve(self, field, template_dir):
                return "resolved"

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            data_file = tmp_path / "section.json"
            data_file.write_text(json.dumps({"name": "Ada"}), encoding="utf-8")

            result = DataService.load(data_file, tmp_path / "templates", resolver=FakeResolver())

            self.assertEqual(result["name"], "resolved")

    def test_load_resolves_raw_and_snippet_fields(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            templates_dir = tmp_path / "templates"
            templates_dir.mkdir(parents=True, exist_ok=True)
            snippets_dir = tmp_path / "snippets"
            snippets_dir.mkdir(parents=True, exist_ok=True)
            data_dir = tmp_path / "data"
            data_dir.mkdir(parents=True, exist_ok=True)

            (snippets_dir / "example.snippet.tex").write_text(
                "Hello <<name>>",
                encoding="utf-8",
            )
            data_file = data_dir / "section.json"
            data_file.write_text(
                json.dumps(
                    {
                        "name": "Ada",
                        "summary": {
                            "_type": "snippet_list",
                            "_snippet": "example.snippet.tex",
                            "items": [{"name": "Ada"}],
                        },
                    }
                ),
                encoding="utf-8",
            )

            fake_config = SimpleNamespace(
                snippets_dir=snippets_dir,
                prompt_dir=tmp_path / "prompts",
                template_dir=templates_dir,
                job_offer_path=tmp_path / "job_offer.txt",
            )
            with patch.object(field_resolver_module, "config", fake_config):
                result = DataService.load(data_file, templates_dir)

            self.assertEqual(result["name"], "Ada")
            self.assertEqual(result["summary"], ["Hello Ada"])


if __name__ == "__main__":
    unittest.main()
