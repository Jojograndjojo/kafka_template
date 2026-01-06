import unittest
import sys
import logging
from unittest.mock import patch, MagicMock, call
from bootstrap.main import main, DEFAULT_CONFIG_PATH


class TestMain(unittest.TestCase):
    def setUp(self):
        self.config_dict = {
            "genesis_root": {
                "bootstrap.servers": "127.0.0.1:29094",
                "security.protocol": "SASL_PLAINTEXT",
                "sasl.mechanism": "PLAIN",
                "sasl.username": "admin",
                "sasl.password": "admin-secret",
            },
            "admin": {
                "bootstrap.servers": "127.0.0.1:29094",
                "security.protocol": "SASL_PLAINTEXT",
                "sasl.mechanism": "SCRAM-SHA-256",
                "sasl.username": "scram-admin",
                "sasl.password": "scram-admin-secret",
            },
            "topics": [
                {"name": "topic1", "num_partitions": 1, "replication_factor": 1}
            ],
            "users": [
                {
                    "name": "user1",
                    "password": "password",
                    "topics": [
                        {
                            "name": "topic1",
                            "permissions": [
                                {"operation": "READ", "permission_type": "ALLOW"}
                            ],
                        }
                    ],
                }
            ],
        }

    @patch("bootstrap.main.logging.basicConfig")
    @patch("bootstrap.main.BootStrapConfig")
    @patch("bootstrap.main.get_yaml_as_dict")
    def test_main_argparse_default(
        self, mock_get_yaml_as_dict, mock_BootStrapConfig, mock_logging
    ):
        """Test that main uses default config path when no args provided"""
        bootstrapconfig = MagicMock()
        bootstrapconfig.is_valid.return_value = (True, "")
        mock_BootStrapConfig.from_dict.return_value = bootstrapconfig
        mock_get_yaml_as_dict.return_value = self.config_dict

        with patch.object(sys, "argv", ["bootstrap/main.py"]):
            # Mock the rest of execution to isolate config loading
            with patch("bootstrap.main.AdminClient"), patch(
                "bootstrap.main.create_user"
            ), patch("bootstrap.main.create_topic"), patch(
                "bootstrap.main.create_acls"
            ):
                main()

        mock_get_yaml_as_dict.assert_called_once_with(file_path=DEFAULT_CONFIG_PATH)
        mock_logging.assert_called()

    @patch("bootstrap.main.BootStrapConfig")
    @patch("bootstrap.main.get_yaml_as_dict")
    def test_main_argparse_custom(self, mock_get_yaml_as_dict, mock_BootStrapConfig):
        """Test that main uses provided config path"""
        bootstrapconfig = MagicMock()
        bootstrapconfig.is_valid.return_value = (True, "")
        mock_BootStrapConfig.from_dict.return_value = bootstrapconfig
        mock_get_yaml_as_dict.return_value = self.config_dict
        custom_path = "custom_config.yml"

        with patch.object(sys, "argv", ["bootstrap/main.py", "--config", custom_path]):
            with patch("bootstrap.main.AdminClient"), patch(
                "bootstrap.main.create_user"
            ), patch("bootstrap.main.create_topic"), patch(
                "bootstrap.main.create_acls"
            ):
                main()

        mock_get_yaml_as_dict.assert_called_once_with(file_path=custom_path)

    @patch("bootstrap.main.create_user")
    @patch("bootstrap.main.BootStrapConfig")
    @patch("bootstrap.main.get_yaml_as_dict")
    def test_main_propagates_exception(
        self, mock_get_yaml_as_dict, mock_BootStrapConfig, mock_create_user
    ):
        """Test that if a helper raises an exception, main lets it propagate"""
        bootstrapconfig = MagicMock()
        bootstrapconfig.is_valid.return_value = (True, "")
        # Minimal config for iteration
        bootstrapconfig.topics = []
        bootstrapconfig.users = []
        mock_BootStrapConfig.from_dict.return_value = bootstrapconfig
        mock_get_yaml_as_dict.return_value = self.config_dict

        # Simulate admin creation failure (or any other step)
        mock_create_user.side_effect = Exception("Critical Failure")

        with patch.object(sys, "argv", ["bootstrap/main.py"]):
            with patch("bootstrap.main.AdminClient"):
                with self.assertRaises(Exception) as cm:
                    main()

        self.assertEqual(str(cm.exception), "Critical Failure")
