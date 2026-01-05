import unittest
from models.config import KafkaConfig


class TestKafkaConfig(unittest.TestCase):
    def setUp(self):
        self.bootstrap_servers = "test-bootstrap-servers"
        self.security_protocol = "test-security-protocol"
        self.sasl_mechanism = "test-sasl-mechanism"
        self.sasl_username = "test-sasl-username"
        self.sasl_password = "test-sasl-password"
        self.group_id = "test-group-id"
        self.auto_offset_reset = "test-auto-offset-reset"

        self.config = KafkaConfig(
            bootstrap_servers=self.bootstrap_servers,
            security_protocol=self.security_protocol,
            sasl_mechanism=self.sasl_mechanism,
            sasl_username=self.sasl_username,
            sasl_password=self.sasl_password,
            group_id=self.group_id,
            auto_offset_reset=self.auto_offset_reset,
        )

    def test_as_admin_config(self):
        self.assertEqual(
            self.config.as_admin_config(),
            {
                "bootstrap.servers": self.bootstrap_servers,
                "security.protocol": self.security_protocol,
                "sasl.mechanism": self.sasl_mechanism,
                "sasl.username": self.sasl_username,
                "sasl.password": self.sasl_password,
            },
        )

    def test_as_user_config(self):
        self.assertEqual(
            self.config.as_user_config(),
            {
                "bootstrap.servers": self.bootstrap_servers,
                "security.protocol": self.security_protocol,
                "sasl.mechanism": self.sasl_mechanism,
                "sasl.username": self.sasl_username,
                "sasl.password": self.sasl_password,
                "group.id": self.group_id,
                "auto.offset.reset": self.auto_offset_reset,
            },
        )
