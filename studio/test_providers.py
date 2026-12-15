"""Offline safety tests for the provider gateway; no API calls or credits used."""
import os
import unittest
from unittest.mock import patch

from studio import providers


class ProviderGateTests(unittest.TestCase):
    def test_paid_generation_blocked_by_default(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit):
                providers.gate(True, 0.01)

    def test_paid_generation_requires_explicit_run_approval(self):
        with patch.dict(os.environ, {
            "STUDIO_ALLOW_PAID_GENERATION": "true",
            "STUDIO_MAX_JOB_USD": "1.00",
        }, clear=True):
            with self.assertRaises(SystemExit):
                providers.gate(False, 0.25)

    def test_paid_generation_requires_positive_estimate(self):
        with patch.dict(os.environ, {
            "STUDIO_ALLOW_PAID_GENERATION": "true",
            "STUDIO_MAX_JOB_USD": "1.00",
        }, clear=True):
            with self.assertRaises(SystemExit):
                providers.gate(True, 0)

    def test_paid_generation_rejects_estimate_over_ceiling(self):
        with patch.dict(os.environ, {
            "STUDIO_ALLOW_PAID_GENERATION": "true",
            "STUDIO_MAX_JOB_USD": "0.10",
        }, clear=True):
            with self.assertRaises(SystemExit):
                providers.gate(True, 0.11)

    def test_paid_generation_accepts_approved_estimate_within_ceiling(self):
        with patch.dict(os.environ, {
            "STUDIO_ALLOW_PAID_GENERATION": "true",
            "STUDIO_MAX_JOB_USD": "1.00",
        }, clear=True):
            providers.gate(True, 0.25)

    def test_result_url_rejects_non_fal_queue_hosts(self):
        with tempfile_directory() as output:
            with self.assertRaises(SystemExit):
                providers.fal_result("https://example.com/steal", output)


class tempfile_directory:
    """Tiny context manager that supplies a path without leaving test files."""
    def __enter__(self):
        import tempfile
        self._temp = tempfile.TemporaryDirectory()
        return os.path.join(self._temp.name, "result")

    def __exit__(self, *exc):
        self._temp.cleanup()


if __name__ == "__main__":
    unittest.main()
