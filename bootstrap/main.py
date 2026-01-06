import argparse
import logging
from bootstrap.admin import create_user, create_topic, create_acls
from confluent_kafka.admin import (
    AdminClient,
    ResourceType,
    AclOperation,
    AclPermissionType,
)
from models.config import BootStrapConfig
from models.utils.yaml_reader import get_yaml_as_dict
from models.utils.acl import get_acl_operation, get_acl_permission_type

DEFAULT_CONFIG_PATH = "config.yml"
logger = logging.getLogger(__name__)


def _provision_topics(admin_client: AdminClient, bootstrap_config: BootStrapConfig):
    for topic_config in bootstrap_config.topics:
        create_topic(
            admin_client=admin_client,
            topic=topic_config.name,
            num_partitions=topic_config.num_partitions,
            replication_factor=topic_config.replication_factor,
        )
        create_acls(
            admin_client=admin_client,
            resource_type=ResourceType.TOPIC,
            resource_name=topic_config.name,
            principal=f"User:{bootstrap_config.admin.sasl_username}",
            operation=AclOperation.ALL,
            permission_type=AclPermissionType.ALLOW,
        )


def _provision_users(admin_client: AdminClient, bootstrap_config: BootStrapConfig):
    for user_config in bootstrap_config.users:
        create_user(
            admin_client=admin_client,
            sasl_username=user_config.name,
            sasl_password=user_config.password,
        )
        for topic in user_config.topics:
            for permission in topic.permissions:
                create_acls(
                    admin_client=admin_client,
                    resource_type=ResourceType.TOPIC,
                    resource_name=topic.name,
                    principal=f"User:{user_config.name}",
                    operation=get_acl_operation(permission.operation),
                    permission_type=get_acl_permission_type(permission.permission_type),
                )


def parse_args():
    parser = argparse.ArgumentParser(description="Kafka Bootstrap Script")
    parser.add_argument(
        "--config",
        type=str,
        default=DEFAULT_CONFIG_PATH,
        help="Path to the bootstrap configuration file",
    )
    return parser.parse_args()


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    args = parse_args()

    config = get_yaml_as_dict(file_path=args.config)
    bootstrap_config = BootStrapConfig.from_dict(config=config)
    valid, justification = bootstrap_config.is_valid()
    if not valid:
        raise ValueError(f"Invalid bootstrap config: {justification}")

    logger.info("Starting bootstrap process...")
    admin_client = AdminClient(bootstrap_config.genesis_root.as_admin_config())

    create_user(
        admin_client=admin_client,
        sasl_username=bootstrap_config.admin.sasl_username,
        sasl_password=bootstrap_config.admin.sasl_password,
    )

    _provision_topics(admin_client, bootstrap_config)
    _provision_users(admin_client, bootstrap_config)

    logger.info("Bootstrap process completed successfully.")


if __name__ == "__main__":
    main()
