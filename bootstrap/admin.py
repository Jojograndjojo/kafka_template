import logging
from confluent_kafka.admin import (
    AdminClient,
    AclBinding,
    ResourceType,
    ResourcePatternType,
    AclOperation,
    AclPermissionType,
    ScramMechanism,
    UserScramCredentialUpsertion,
    ScramCredentialInfo,
    NewTopic,
)
from confluent_kafka import KafkaException, KafkaError

logger = logging.getLogger(__name__)


def create_user(
    admin_client: AdminClient,
    sasl_username: str,
    sasl_password: str,
) -> None:
    credential_info = ScramCredentialInfo(ScramMechanism.SCRAM_SHA_256, 4096)
    upsertion = UserScramCredentialUpsertion(
        sasl_username, credential_info, sasl_password.encode("utf-8")
    )
    fs = admin_client.alter_user_scram_credentials([upsertion])
    for u, f in fs.items():
        try:
            f.result(timeout=10)
            logger.info(f"User {u} created/updated with SCRAM-SHA-256")
        except Exception as e:
            logger.error(f"Failed to create user credentials for {u}: {e}")
            raise e


def create_topic(
    admin_client: AdminClient,
    topic: str,
    num_partitions: int,
    replication_factor: int,
) -> None:
    fs = admin_client.create_topics(
        [
            NewTopic(
                topic,
                num_partitions=num_partitions,
                replication_factor=replication_factor,
            )
        ]
    )
    for t, f in fs.items():
        try:
            f.result(timeout=10)
            logger.info(f"Topic {topic} created")
        except KafkaException as e:
            if e.args[0].code() == KafkaError.TOPIC_ALREADY_EXISTS:
                logger.info(f"Topic {topic} already exists")
            else:
                logger.error(f"Failed to create topic {topic}: {e}")
                raise e
        except Exception as e:
            logger.error(f"Failed to create topic {topic}: {e}")
            raise e


def create_acls(
    admin_client: AdminClient,
    resource_type: ResourceType,
    resource_name: str,
    principal: str,
    operation: AclOperation,
    permission_type: AclPermissionType,
) -> None:
    acl_binding = AclBinding(
        resource_type,
        resource_name,
        ResourcePatternType.LITERAL,
        principal,
        "*",
        operation,
        permission_type,
    )
    fs = admin_client.create_acls([acl_binding])
    for a, f in fs.items():
        try:
            f.result(timeout=10)
            logger.info(f"ACL created for {a}")
        except Exception as e:
            logger.error(f"Failed to create ACL for {a}: {e}")
            raise e
