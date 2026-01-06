import yaml


def get_yaml_as_dict(file_path: str) -> dict:
    with open(file_path, "r") as f:
        return yaml.safe_load(f)
