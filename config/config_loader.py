from pathlib import Path
from typing import Any

import yaml

from config.default_config import DEFAULT_CONFIG


class ConfigLoader:
    def __init__(self, root_path: str | Path) -> None:
        self.root_path = Path(root_path).resolve()
        self.config_path = self.root_path / "codebaseos.yaml"

    def load(self) -> dict[str, Any]:
        if not self.config_path.exists():
            return DEFAULT_CONFIG

        data = yaml.safe_load(self.config_path.read_text(encoding="utf-8")) or {}

        return self._merge(DEFAULT_CONFIG, data)

    def exists(self) -> bool:
        return self.config_path.exists()

    def _merge(self, base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
        merged = dict(base)

        for key, value in override.items():
            if (
                key in merged
                and isinstance(merged[key], dict)
                and isinstance(value, dict)
            ):
                merged[key] = self._merge(merged[key], value)
            else:
                merged[key] = value

        return merged