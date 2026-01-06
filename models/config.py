from dataclasses import dataclass
from models.utils.config_value import get_value


@dataclass
class AdminConfig:
    bootstrap_servers: str
    security_protocol: str
    sasl_mechanism: str
    sasl_username: str
    sasl_password: str
    group_id: str | None = None
    auto_offset_reset: str | None = None

    @classmethod
    def from_dict(cls, config: dict) -> "AdminConfig":
        return AdminConfig(
            bootstrap_servers=get_value(config["bootstrap.servers"]),
            security_protocol=get_value(config["security.protocol"]),
            sasl_mechanism=get_value(config["sasl.mechanism"]),
            sasl_username=get_value(config["sasl.username"]),
            sasl_password=get_value(config["sasl.password"]),
            group_id=get_value(config.get("group.id", "")),
            auto_offset_reset=get_value(config.get("auto.offset.reset", "")),
        )

    def as_admin_config(self):
        config = {
            "bootstrap.servers": self.bootstrap_servers,
            "security.protocol": self.security_protocol,
            "sasl.mechanism": self.sasl_mechanism,
            "sasl.username": self.sasl_username,
            "sasl.password": self.sasl_password,
        }
        if self.group_id and self.group_id != "":
            config["group.id"] = self.group_id
        if self.auto_offset_reset and self.auto_offset_reset != "":
            config["auto.offset.reset"] = self.auto_offset_reset
        return config


@dataclass
class TopicConfig:
    name: str
    num_partitions: int
    replication_factor: int

    @classmethod
    def from_dict(cls, config: dict) -> "TopicConfig":
        return TopicConfig(
            name=get_value(config["name"]),
            num_partitions=get_value(config["num_partitions"]),
            replication_factor=get_value(config["replication_factor"]),
        )


@dataclass
class TopicPermissionConfig:
    operation: str
    permission_type: str

    @classmethod
    def from_dict(cls, config: dict) -> "TopicPermissionConfig":
        return TopicPermissionConfig(
            operation=get_value(config["operation"]),
            permission_type=get_value(config["permission_type"]),
        )


@dataclass
class UserTopicConfig:
    name: str
    permissions: list[TopicPermissionConfig]

    @classmethod
    def from_dict(cls, config: dict) -> "UserTopicConfig":
        return UserTopicConfig(
            name=get_value(config["name"]),
            permissions=[
                TopicPermissionConfig.from_dict(p) for p in config["permissions"]
            ],
        )


@dataclass
class UserConfig:
    name: str
    password: str
    topics: list[UserTopicConfig]

    @classmethod
    def from_dict(cls, config: dict) -> "UserConfig":
        return UserConfig(
            name=get_value(config["name"]),
            password=get_value(config["password"]),
            topics=[UserTopicConfig.from_dict(t) for t in config["topics"]],
        )


@dataclass
class BootStrapConfig:
    genesis_root: AdminConfig
    admin: AdminConfig
    topics: list[TopicConfig]
    users: list[UserConfig]

    @classmethod
    def from_dict(cls, config: dict) -> "BootStrapConfig":
        return BootStrapConfig(
            genesis_root=AdminConfig.from_dict(config["genesis_root"]),
            admin=AdminConfig.from_dict(config["admin"]),
            topics=[TopicConfig.from_dict(t) for t in config["topics"]],
            users=[UserConfig.from_dict(u) for u in config["users"]],
        )

    def is_valid(self) -> (bool, str):
        if self.genesis_root is None:
            return False, "genesis_root is None"
        if self.admin is None:
            return False, "admin is None"

        topic_names = [topic.name for topic in self.topics]
        for user in self.users:
            for topic in user.topics:
                if topic.name not in topic_names:
                    return False, f"topic {topic.name} not found in topics"

        return True, ""
