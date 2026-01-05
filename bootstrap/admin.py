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


def create_admin_client(
    bootstrap_servers: str,
    security_protocol: str,
    sasl_mechanism: str,
    sasl_username: str,
    sasl_password: str,
) -> AdminClient:
    admin_client = AdminClient(
        {
            "bootstrap.servers": bootstrap_servers,
            "security.protocol": security_protocol,
            "sasl.mechanism": sasl_mechanism,
            "sasl.username": sasl_username,
            "sasl.password": sasl_password,
        }
    )
    credential_info = ScramCredentialInfo(ScramMechanism.SCRAM_SHA_256, 4096)
    upsertion = UserScramCredentialUpsertion(
        "user", credential_info, "password".encode("utf-8")
    )
    fs = admin_client.alter_user_scram_credentials([upsertion])
    for u, f in fs.items():
        try:
            f.result(timeout=10)
            print(f"User {u} created/updated with SCRAM-SHA-256")
        except Exception as e:
            print(f"Failed to create user credentials: {e}")
    return admin_client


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
            print(f"Topic {topic} created")
        except Exception as e:
            print(f"Failed to create topic: {e}")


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
            print(f"ACL created for {a}")
        except Exception as e:
            print(f"Failed to create ACL: {e}")
