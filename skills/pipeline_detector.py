from pathlib import Path
from typing import Any

import yaml

from core.exceptions import SkillError
from core.models import DetectedFile


class PipelineDetector:
    def __init__(self, root_path: str | Path) -> None:
        self.root_path = Path(root_path).resolve()

    def detect_pipelines(self, files: list[DetectedFile]) -> list[dict]:
        pipelines: list[dict] = []

        for file in files:
            file_path = self.root_path / file.path

            if not file_path.exists():
                continue

            normalized_path = file.path.replace("\\", "/").lower()

            if file.type == "github_actions_workflow" or ".github/workflows/" in normalized_path:
                pipelines.append(self._read_github_actions(file_path, file.path))

            if file.type == "azure_devops_pipeline" or normalized_path.endswith(
                ("azure-pipelines.yml", "azure-pipelines.yaml")
            ):
                pipelines.append(self._read_azure_devops(file_path, file.path))

        return pipelines

    def _read_github_actions(self, file_path: Path, relative_path: str) -> dict:
        data = self._read_yaml(file_path)

        return {
            "provider": "GitHub Actions",
            "path": relative_path,
            "name": data.get("name") or file_path.stem,
            "triggers": self._normalize_triggers(data.get("on")),
            "jobs": list((data.get("jobs") or {}).keys()),
            "stages": [],
        }

    def _read_azure_devops(self, file_path: Path, relative_path: str) -> dict:
        data = self._read_yaml(file_path)

        stages = data.get("stages") or []
        jobs = data.get("jobs") or []

        return {
            "provider": "Azure DevOps",
            "path": relative_path,
            "name": file_path.stem,
            "triggers": self._normalize_azure_triggers(data),
            "jobs": self._extract_named_items(jobs),
            "stages": self._extract_named_items(stages),
        }

    def _read_yaml(self, file_path: Path) -> dict[str, Any]:
        try:
            return yaml.safe_load(file_path.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as ex:
            raise SkillError(f"Failed to parse pipeline YAML file: {file_path}") from ex

    def _normalize_triggers(self, raw_triggers: Any) -> list[str]:
        if raw_triggers is None:
            return []

        if isinstance(raw_triggers, str):
            return [raw_triggers]

        if isinstance(raw_triggers, list):
            return [str(trigger) for trigger in raw_triggers]

        if isinstance(raw_triggers, dict):
            return [str(trigger) for trigger in raw_triggers.keys()]

        return [str(raw_triggers)]

    def _normalize_azure_triggers(self, data: dict[str, Any]) -> list[str]:
        triggers: list[str] = []

        if "trigger" in data:
            triggers.append("trigger")

        if "pr" in data:
            triggers.append("pr")

        if "schedules" in data:
            triggers.append("schedules")

        if "resources" in data:
            triggers.append("resources")

        return triggers

    def _extract_named_items(self, raw_items: Any) -> list[str]:
        if not raw_items:
            return []

        if isinstance(raw_items, dict):
            return list(raw_items.keys())

        if isinstance(raw_items, list):
            names: list[str] = []

            for item in raw_items:
                if isinstance(item, dict):
                    name = item.get("stage") or item.get("job") or item.get("deployment")

                    if name:
                        names.append(str(name))

            return names

        return []