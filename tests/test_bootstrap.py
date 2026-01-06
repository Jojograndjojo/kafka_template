from typing import Tuple
import unittest
from bootstrap.admin import (
    create_user,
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
from confluent_kafka import KafkaException, KafkaError
from unittest.mock import patch, MagicMock


class TestBootstrap(unittest.TestCase):
    def setUp(self):
        self.bootstrap_servers = "test-bootstrap-servers"
        self.security_protocol = "test-security-protocol"
        self.sasl_mechanism = "test-sasl-mechanism"
        self.sasl_username = "test-sasl-username"
        self.sasl_password = "test-sasl-password"

    def _create_mock_future(self, exception=None):
        future = MagicMock()
        if exception:
            future.result.side_effect = exception
        else:
            future.result.return_value = None
        return future

    def _create_kafka_exception(self, error_code):
        error = MagicMock(spec=KafkaError)
        error.code.return_value = error_code
        return KafkaException(error)

    @patch("bootstrap.admin.UserScramCredentialUpsertion")
    @patch("bootstrap.admin.ScramCredentialInfo")
    def test_create_user_success(
        self,
        mock_scram_credential_info,
        mock_user_scram_credential_upsertion,
    ):
        admin_client = MagicMock()
        user = MagicMock()
        scram_credential_info = MagicMock()
        upsertion = MagicMock()

        mock_scram_credential_info.return_value = scram_credential_info
        mock_user_scram_credential_upsertion.return_value = upsertion

        # Mock success future
        fs = {self.sasl_username: self._create_mock_future()}
        admin_client.alter_user_scram_credentials.return_value = fs

        create_user(
            admin_client=admin_client,
            sasl_username=self.sasl_username,
            sasl_password=self.sasl_password,
        )

        mock_scram_credential_info.assert_called_once_with(
            ScramMechanism.SCRAM_SHA_256, 4096
        )
        mock_user_scram_credential_upsertion.assert_called_once_with(
            self.sasl_username,
            scram_credential_info,
            self.sasl_password.encode("utf-8"),
        )
        admin_client.alter_user_scram_credentials.assert_called_once_with([upsertion])

    def test_create_user_failure(self):
        admin_client = MagicMock()
        # Mock failure future
        error = Exception("Network Error")
        fs = {self.sasl_username: self._create_mock_future(exception=error)}
        admin_client.alter_user_scram_credentials.return_value = fs

        with self.assertRaises(Exception):
            create_user(
                admin_client=admin_client,
                sasl_username=self.sasl_username,
                sasl_password=self.sasl_password,
            )

    def test_create_topic_success(self):
        num_partitions = 1
        replication_factor = 1
        topic = "test-topic"
        admin_client = MagicMock()
        fs = {topic: self._create_mock_future()}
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

    def test_create_topic_exists(self):
        num_partitions = 1
        replication_factor = 1
        topic = "test-topic"
        admin_client = MagicMock()

        # Mock TopicAlreadyExists error
        exception = self._create_kafka_exception(KafkaError.TOPIC_ALREADY_EXISTS)
        fs = {topic: self._create_mock_future(exception=exception)}
        admin_client.create_topics.return_value = fs

        # Should NOT raise exception
        create_topic(
            admin_client=admin_client,
            topic=topic,
            num_partitions=num_partitions,
            replication_factor=replication_factor,
        )

    def test_create_topic_failure(self):
        num_partitions = 1
        replication_factor = 1
        topic = "test-topic"
        admin_client = MagicMock()

        # Mock Unknown error
        exception = self._create_kafka_exception(KafkaError.UNKNOWN_TOPIC_OR_PART)
        fs = {topic: self._create_mock_future(exception=exception)}
        admin_client.create_topics.return_value = fs

        with self.assertRaises(KafkaException):
            create_topic(
                admin_client=admin_client,
                topic=topic,
                num_partitions=num_partitions,
                replication_factor=replication_factor,
            )

    @patch("bootstrap.admin.AclBinding")
    def test_create_acls_success(self, mock_acl_binding):
        acl_binding = MagicMock()
        mock_acl_binding.return_value = acl_binding
        resource_type = ResourceType.TOPIC
        resource_name = "test-topic"
        principal = "User:user"
        operation = AclOperation.ALL
        permission_type = AclPermissionType.ALLOW
        admin = MagicMock()

        fs = {acl_binding: self._create_mock_future()}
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
