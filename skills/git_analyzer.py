import subprocess
from pathlib import Path

from core.exceptions import SkillError


class GitAnalyzer:
    def __init__(self, root_path: str | Path) -> None:
        self.root_path = Path(root_path).resolve()

    def is_git_repo(self) -> bool:
        result = self._run_git(["rev-parse", "--is-inside-work-tree"], allow_failure=True)
        return result.strip().lower() == "true"

    def get_status(self) -> str:
        self._ensure_git_repo()
        return self._run_git(["status", "--short"])

    def get_changed_files(self, base_branch: str | None = None) -> list[str]:
        self._ensure_git_repo()

        if base_branch:
            output = self._run_git(["diff", "--name-only", base_branch])
        else:
            output = self._run_git(["diff", "--name-only"])

        return [line.strip() for line in output.splitlines() if line.strip()]

    def get_diff_summary(self, base_branch: str | None = None) -> str:
        self._ensure_git_repo()

        if base_branch:
            return self._run_git(["diff", "--stat", base_branch])

        return self._run_git(["diff", "--stat"])

    def get_recent_commits(self, limit: int = 5) -> list[str]:
        self._ensure_git_repo()

        output = self._run_git(
            [
                "log",
                f"-{limit}",
                "--pretty=format:%h | %an | %s",
            ]
        )

        return [line.strip() for line in output.splitlines() if line.strip()]

    def get_current_branch(self) -> str:
        self._ensure_git_repo()
        return self._run_git(["branch", "--show-current"]).strip()

    def analyze_changes(self, base_branch: str | None = None) -> dict:
        self._ensure_git_repo()

        changed_files = self.get_changed_files(base_branch)
        status = self.get_status()
        diff_summary = self.get_diff_summary(base_branch)
        recent_commits = self.get_recent_commits()

        return {
            "branch": self.get_current_branch(),
            "base_branch": base_branch,
            "changed_files": changed_files,
            "status": status,
            "diff_summary": diff_summary,
            "recent_commits": recent_commits,
            "risk_flags": self._detect_risk_flags(changed_files),
        }

    def _detect_risk_flags(self, changed_files: list[str]) -> list[str]:
        flags: list[str] = []

        lowered_files = [file.lower().replace("\\", "/") for file in changed_files]

        if any(file.endswith((".csproj", "package.json", "requirements.txt", "pyproject.toml")) for file in lowered_files):
            flags.append("Dependency files changed")

        if any("docker-compose" in file or file.endswith("dockerfile") for file in lowered_files):
            flags.append("Docker configuration changed")

        if any(".github/workflows/" in file or "azure-pipelines" in file for file in lowered_files):
            flags.append("CI/CD pipeline files changed")

        if any("migration" in file for file in lowered_files):
            flags.append("Database migration files changed")

        if any(file.endswith((".env", ".json", ".yaml", ".yml", ".toml")) for file in lowered_files):
            flags.append("Configuration files changed")

        if len(changed_files) >= 20:
            flags.append("Large change set detected")

        return flags

    def _ensure_git_repo(self) -> None:
        if not self.is_git_repo():
            raise SkillError(f"Path is not inside a Git repository: {self.root_path}")

    def _run_git(self, args: list[str], allow_failure: bool = False) -> str:
        try:
            completed = subprocess.run(
                ["git", *args],
                cwd=self.root_path,
                capture_output=True,
                text=True,
                check=not allow_failure,
            )

            if completed.returncode != 0 and allow_failure:
                return ""

            return completed.stdout.strip()

        except FileNotFoundError as ex:
            raise SkillError("Git is not installed or is not available on PATH.") from ex

        except subprocess.CalledProcessError as ex:
            error_message = ex.stderr.strip() or ex.stdout.strip()
            raise SkillError(f"Git command failed: {error_message}") from ex