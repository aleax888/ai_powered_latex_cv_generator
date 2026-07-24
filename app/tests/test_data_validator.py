import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from errors.error_boundary import DataResolutionError
from validations.data_validator import DataValidator


class DataValidatorTest(unittest.TestCase):
    def test_validate_section_payload_accepts_object(self):
        payload = {"name": "Ada"}
        self.assertEqual(DataValidator.validate_section_payload(payload), payload)

    def test_validate_section_payload_rejects_non_object(self):
        with self.assertRaises(DataResolutionError):
            DataValidator.validate_section_payload(["Ada"])


if __name__ == "__main__":
    unittest.main()
