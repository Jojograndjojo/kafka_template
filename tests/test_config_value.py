import unittest
from models.utils.config_value import get_value
from unittest.mock import patch


class TestConfigValue(unittest.TestCase):
    def test_get_value(self):
        self.assertEqual(get_value("test"), "test")

    @patch("os.getenv")
    def test_get_value_from_env(self, mock_getenv):
        env_value = "test1"
        mock_getenv.return_value = env_value
        self.assertEqual(get_value("${TEST}"), env_value)
        mock_getenv.assert_called_once_with("TEST")
