from typing import Any
import os


def get_value(config_value: Any) -> str | None:
    if (
        isinstance(config_value, str)
        and config_value.startswith("${")
        and config_value.endswith("}")
    ):
        return os.getenv(config_value[2:-1])
    return config_value
