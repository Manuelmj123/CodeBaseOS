from pathlib import Path

from config.default_config import DEFAULT_CONFIG
from core.exceptions import SkillError
from core.models import DetectedFile


class RepoScanner:
    def __init__(
        self,
        root_path: str | Path,
        ignore_dirs: list[str] | None = None,
        max_depth: int | None = None,
    ) -> None:
        self.root_path = Path(root_path).resolve()
        self.ignore_dirs = set(ignore_dirs or DEFAULT_CONFIG["scan"]["ignore_dirs"])
        self.max_depth = max_depth or DEFAULT_CONFIG["scan"]["max_depth"]

    def scan(self) -> list[DetectedFile]:
        if not self.root_path.exists():
            raise SkillError(f"Repository path does not exist: {self.root_path}")

        if not self.root_path.is_dir():
            raise SkillError(f"Repository path is not a directory: {self.root_path}")

        detected_files: list[DetectedFile] = []

        for path in self.root_path.rglob("*"):
            if not path.is_file():
                continue

            if self._should_ignore(path):
                continue

            detected_files.append(
                DetectedFile(
                    path=str(path.relative_to(self.root_path)),
                    type=self._detect_file_type(path),
                )
            )

        return detected_files

    def _should_ignore(self, path: Path) -> bool:
        relative_parts = path.relative_to(self.root_path).parts

        if any(part in self.ignore_dirs for part in relative_parts):
            return True

        if len(relative_parts) > self.max_depth:
            return True

        return False

    def _detect_file_type(self, path: Path) -> str:
        name = path.name.lower()
        suffix = path.suffix.lower()

        if name.endswith(".csproj"):
            return "dotnet_project"

        if name == "package.json":
            return "node_package"

        if name in {"requirements.txt", "pyproject.toml"}:
            return "python_project"

        if name in {"docker-compose.yml", "docker-compose.yaml"}:
            return "docker_compose"

        if name == "dockerfile":
            return "dockerfile"

        if ".github/workflows" in str(path).replace("\\", "/"):
            return "github_actions_workflow"

        if name in {"azure-pipelines.yml", "azure-pipelines.yaml"}:
            return "azure_devops_pipeline"

        if suffix in {".cs", ".cshtml"}:
            return "csharp_source"

        if suffix in {".js", ".jsx", ".ts", ".tsx"}:
            return "javascript_source"

        if suffix == ".py":
            return "python_source"

        if suffix in {".json", ".yaml", ".yml", ".toml", ".env"}:
            return "config"

        if suffix in {".md", ".txt"}:
            return "documentation"

        return "unknown"