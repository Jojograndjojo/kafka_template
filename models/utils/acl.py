from confluent_kafka.admin import AclOperation, AclPermissionType


def get_acl_operation(operation: str) -> AclOperation:
    match operation.upper():
        case "ALL":
            return AclOperation.ALL
        case "READ":
            return AclOperation.READ
        case "WRITE":
            return AclOperation.WRITE
        case "CREATE":
            return AclOperation.CREATE
        case "DELETE":
            return AclOperation.DELETE
        case "ALTER":
            return AclOperation.ALTER
        case "DESCRIBE":
            return AclOperation.DESCRIBE
        case "ALTER_CONFIGS":
            return AclOperation.ALTER_CONFIGS
        case "DESCRIBE_CONFIGS":
            return AclOperation.DESCRIBE_CONFIGS
        case "CLUSTER_ACTION":
            return AclOperation.CLUSTER_ACTION
        case "IDEMPOTEN_WRITE":
            return AclOperation.IDEMPOTEN_WRITE
        case _:
            raise ValueError(f"Invalid operation: {operation}")


def get_acl_permission_type(permission_type: str) -> AclPermissionType:
    match permission_type.upper():
        case "ALLOW":
            return AclPermissionType.ALLOW
        case "DENY":
            return AclPermissionType.DENY
        case _:
            raise ValueError(f"Invalid permission type: {permission_type}")
