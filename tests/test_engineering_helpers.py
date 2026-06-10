import os
import unittest
from unittest.mock import patch

from config.settings import MissingConfigError, get_env, get_int_env
from utils.tracing import new_trace_id


class SettingsTests(unittest.TestCase):
    def test_get_env_reads_default(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(get_env("MISSING_SETTING", "fallback"), "fallback")

    def test_required_env_raises(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(MissingConfigError):
                get_env("MISSING_SETTING", required=True)

    def test_int_env_parses_value(self):
        with patch.dict(os.environ, {"SERVICE_PORT": "9000"}):
            self.assertEqual(get_int_env("SERVICE_PORT", 8000), 9000)


class TracingTests(unittest.TestCase):
    def test_trace_id_has_prefix(self):
        self.assertTrue(new_trace_id("unit").startswith("unit-"))


if __name__ == "__main__":
    unittest.main()
