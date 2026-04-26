import json
from pathlib import Path


def save_config(path: str, config: dict) -> None:
    """Save the current runtime config to JSON."""

    config_path = Path(path)
    config_path.parent.mkdir(parents=True, exist_ok=True)

    with config_path.open("w", encoding="utf-8") as file:
        json.dump(config, file, indent=2, ensure_ascii=False)
        file.write("\n")
