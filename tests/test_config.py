import unittest
from unittest.mock import patch
from models.config import (
    AdminConfig,
    TopicConfig,
    UserConfig,
    UserTopicConfig,
    TopicPermissionConfig,
    BootStrapConfig,
)


class TestAdminConfig(unittest.TestCase):
    def setUp(self):
        self.bootstrap_servers = "test-bootstrap-servers"
        self.security_protocol = "test-security-protocol"
        self.sasl_mechanism = "test-sasl-mechanism"
        self.sasl_username = "test-sasl-username"
        self.sasl_password = "test-sasl-password"

    @patch("models.config.get_value")
    def test_from_dict(self, mock_get_value):
        mock_get_value.side_effect = [
            self.bootstrap_servers,
            self.security_protocol,
            self.sasl_mechanism,
            self.sasl_username,
            self.sasl_password,
            "",
            "",
        ]

        self.assertEqual(
            AdminConfig.from_dict(
                {
                    "bootstrap.servers": self.bootstrap_servers,
                    "security.protocol": self.security_protocol,
                    "sasl.mechanism": self.sasl_mechanism,
                    "sasl.username": self.sasl_username,
                    "sasl.password": self.sasl_password,
                }
            ),
            AdminConfig(
                bootstrap_servers=self.bootstrap_servers,
                security_protocol=self.security_protocol,
                sasl_mechanism=self.sasl_mechanism,
                sasl_username=self.sasl_username,
                sasl_password=self.sasl_password,
                group_id="",
                auto_offset_reset="",
            ),
        )


class TestBootStrapConfig(unittest.TestCase):
    def test_is_valid_is_true(self):
        genesis_root = AdminConfig(
            bootstrap_servers="test-bootstrap-servers",
            security_protocol="test-security-protocol",
            sasl_mechanism="test-sasl-mechanism",
            sasl_username="test-sasl-username",
            sasl_password="test-sasl-password",
        )
        admin = AdminConfig(
            bootstrap_servers="test-bootstrap-servers",
            security_protocol="test-security-protocol",
            sasl_mechanism="test-sasl-mechanism",
            sasl_username="test-sasl-username",
            sasl_password="test-sasl-password",
        )
        topics = [
            TopicConfig(
                name="test-topic",
                num_partitions=1,
                replication_factor=1,
            )
        ]
        users = [
            UserConfig(
                name="test-user",
                password="test-password",
                topics=[
                    UserTopicConfig(
                        name="test-topic",
                        permissions=[
                            TopicPermissionConfig(
                                operation="ALL",
                                permission_type="ALLOW",
                            )
                        ],
                    )
                ],
            )
        ]
        valid, justification = BootStrapConfig(
            genesis_root, admin, topics, users
        ).is_valid()
        self.assertTrue(valid)
        self.assertEqual(justification, "")

    def test_is_valid_is_false_if_genesis_root_is_none(self):
        admin = AdminConfig(
            bootstrap_servers="test-bootstrap-servers",
            security_protocol="test-security-protocol",
            sasl_mechanism="test-sasl-mechanism",
            sasl_username="test-sasl-username",
            sasl_password="test-sasl-password",
        )
        topics = [
            TopicConfig(
                name="test-topic",
                num_partitions=1,
                replication_factor=1,
            )
        ]
        users = [
            UserConfig(
                name="test-user",
                password="test-password",
                topics=[
                    UserTopicConfig(
                        name="test-topic",
                        permissions=[
                            TopicPermissionConfig(
                                operation="ALL",
                                permission_type="ALLOW",
                            )
                        ],
                    )
                ],
            )
        ]
        valid, justification = BootStrapConfig(None, admin, topics, users).is_valid()
        self.assertFalse(valid)
        self.assertEqual(justification, "genesis_root is None")

    def test_is_valid_is_false_if_admin_is_none(self):
        genesis_root = AdminConfig(
            bootstrap_servers="test-bootstrap-servers",
            security_protocol="test-security-protocol",
            sasl_mechanism="test-sasl-mechanism",
            sasl_username="test-sasl-username",
            sasl_password="test-sasl-password",
        )
        topics = [
            TopicConfig(
                name="test-topic",
                num_partitions=1,
                replication_factor=1,
            )
        ]
        users = [
            UserConfig(
                name="test-user",
                password="test-password",
                topics=[
                    UserTopicConfig(
                        name="test-topic",
                        permissions=[
                            TopicPermissionConfig(
                                operation="ALL",
                                permission_type="ALLOW",
                            )
                        ],
                    )
                ],
            )
        ]
        valid, justification = BootStrapConfig(
            genesis_root, None, topics, users
        ).is_valid()
        self.assertFalse(valid)
        self.assertEqual(justification, "admin is None")

    def test_is_valid_is_false_if_users_permissions_match_non_existing_topics(self):
        genesis_root = AdminConfig(
            bootstrap_servers="test-bootstrap-servers",
            security_protocol="test-security-protocol",
            sasl_mechanism="test-sasl-mechanism",
            sasl_username="test-sasl-username",
            sasl_password="test-sasl-password",
        )
        admin = AdminConfig(
            bootstrap_servers="test-bootstrap-servers",
            security_protocol="test-security-protocol",
            sasl_mechanism="test-sasl-mechanism",
            sasl_username="test-sasl-username",
            sasl_password="test-sasl-password",
        )
        topics = [
            TopicConfig(
                name="test-topic",
                num_partitions=1,
                replication_factor=1,
            )
        ]
        users = [
            UserConfig(
                name="test-user",
                password="test-password",
                topics=[
                    UserTopicConfig(
                        name="non-existing-topic",
                        permissions=[
                            TopicPermissionConfig(
                                operation="ALL",
                                permission_type="ALLOW",
                            )
                        ],
                    )
                ],
            )
        ]
        valid, justification = BootStrapConfig(
            genesis_root, admin, topics, users
        ).is_valid()
        self.assertFalse(valid)
        self.assertEqual(justification, "topic non-existing-topic not found in topics")
