from typing import Tuple
import unittest
from bootstrap.admin import (
    create_admin_client,
    create_topic,
    create_acls,
    NewTopic,
    ScramMechanism,
    ResourceType,
    AclBinding,
    AclOperation,
    AclPermissionType,
    UserScramCredentialUpsertion,
    ScramCredentialInfo,
    ResourcePatternType,
)
from unittest.mock import patch, MagicMock


class TestBootstrap(unittest.TestCase):
    def setUp(self):
        self.bootstrap_servers = "test-bootstrap-servers"
        self.security_protocol = "test-security-protocol"
        self.sasl_mechanism = "test-sasl-mechanism"
        self.sasl_username = "test-sasl-username"
        self.sasl_password = "test-sasl-password"

    @patch("bootstrap.admin.UserScramCredentialUpsertion")
    @patch("bootstrap.admin.ScramCredentialInfo")
    @patch("bootstrap.admin.AdminClient")
    def test_create_admin_client(
        self,
        mock_admin_client,
        mock_scram_credential_info,
        mock_user_scram_credential_upsertion,
    ):
        user = MagicMock()
        item = MagicMock()
        items = [item]
        admin_client = MagicMock()
        fs = MagicMock()
        fs.items.return_value = [(user, item)]
        admin_client.alter_user_scram_credentials.return_value = fs
        scram_credential_info = MagicMock()
        upsertion = MagicMock()

        mock_admin_client.return_value = admin_client
        mock_scram_credential_info.return_value = scram_credential_info
        mock_user_scram_credential_upsertion.return_value = upsertion

        returned_admin_client = create_admin_client(
            bootstrap_servers=self.bootstrap_servers,
            security_protocol=self.security_protocol,
            sasl_mechanism=self.sasl_mechanism,
            sasl_username=self.sasl_username,
            sasl_password=self.sasl_password,
        )
        mock_admin_client.assert_called_once_with(
            {
                "bootstrap.servers": self.bootstrap_servers,
                "security.protocol": self.security_protocol,
                "sasl.mechanism": self.sasl_mechanism,
                "sasl.username": self.sasl_username,
                "sasl.password": self.sasl_password,
            }
        )
        mock_scram_credential_info.assert_called_once_with(
            ScramMechanism.SCRAM_SHA_256, 4096
        )
        mock_user_scram_credential_upsertion.assert_called_once_with(
            "user", scram_credential_info, "password".encode("utf-8")
        )
        admin_client.alter_user_scram_credentials.assert_called_once_with([upsertion])
        self.assertEqual(returned_admin_client, admin_client)

    def test_create_topic(self):
        num_partitions = 1
        replication_factor = 1
        topic = "test-topic"
        admin_client = MagicMock()
        fs = MagicMock()
        fs.items.return_value = [(topic, MagicMock())]
        admin_client.create_topics.return_value = fs

        create_topic(
            admin_client=admin_client,
            topic=topic,
            num_partitions=num_partitions,
            replication_factor=replication_factor,
        )
        admin_client.create_topics.assert_called_once_with(
            [
                NewTopic(
                    topic,
                    num_partitions=num_partitions,
                    replication_factor=replication_factor,
                )
            ]
        )

    @patch("bootstrap.admin.AclBinding")
    def test_create_acls(self, mock_acl_binding):
        acl_binding = MagicMock()
        mock_acl_binding.return_value = acl_binding
        resource_type = ResourceType.TOPIC
        resource_name = "test-topic"
        principal = "User:user"
        operation = AclOperation.ALL
        permission_type = AclPermissionType.ALLOW
        admin = MagicMock()
        fs = MagicMock()
        fs.items.return_value = [(resource_name, MagicMock())]
        admin.create_acls.return_value = fs

        create_acls(
            admin_client=admin,
            resource_type=resource_type,
            resource_name=resource_name,
            principal=principal,
            operation=operation,
            permission_type=permission_type,
        )

        mock_acl_binding.assert_called_once_with(
            resource_type,
            resource_name,
            ResourcePatternType.LITERAL,
            principal,
            "*",
            operation,
            permission_type,
        )
        admin.create_acls.assert_called_once_with([acl_binding])
