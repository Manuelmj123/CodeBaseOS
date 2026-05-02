from pathlib import Path
from typing import Any

import yaml

from core.exceptions import SkillError
from core.models import DetectedFile, DetectedService


class DockerDetector:
    def __init__(self, root_path: str | Path) -> None:
        self.root_path = Path(root_path).resolve()

    def detect_services(self, files: list[DetectedFile]) -> list[DetectedService]:
        services: list[DetectedService] = []

        for file in files:
            file_path = self.root_path / file.path

            if not file_path.exists():
                continue

            if file.type == "docker_compose":
                services.extend(self._read_docker_compose(file_path))

            if file.type == "dockerfile":
                services.append(
                    DetectedService(
                        name=file_path.parent.name,
                        type="dockerfile",
                        path=str(file_path.relative_to(self.root_path)),
                        metadata={
                            "dockerfile": str(file_path.relative_to(self.root_path)),
                        },
                    )
                )

        return services

    def _read_docker_compose(self, file_path: Path) -> list[DetectedService]:
        try:
            data = yaml.safe_load(file_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as ex:
            raise SkillError(f"Failed to parse Docker Compose file: {file_path}") from ex

        raw_services: dict[str, Any] = data.get("services", {})
        detected_services: list[DetectedService] = []

        for service_name, service_config in raw_services.items():
            detected_services.append(
                DetectedService(
                    name=service_name,
                    type="docker_compose_service",
                    path=str(file_path.relative_to(self.root_path)),
                    metadata={
                        "image": service_config.get("image"),
                        "build": service_config.get("build"),
                        "ports": service_config.get("ports", []),
                        "environment": self._normalize_environment(service_config.get("environment")),
                        "depends_on": service_config.get("depends_on", []),
                    },
                )
            )

        return detected_services

    def _normalize_environment(self, environment: Any) -> dict[str, str]:
        normalized: dict[str, str] = {}

        if environment is None:
            return normalized

        if isinstance(environment, dict):
            return {str(key): str(value) for key, value in environment.items()}

        if isinstance(environment, list):
            for item in environment:
                if not isinstance(item, str):
                    continue

                if "=" not in item:
                    normalized[item] = ""
                    continue

                key, value = item.split("=", 1)
                normalized[key] = value

        return normalized