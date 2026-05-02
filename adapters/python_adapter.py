from core.models import DetectedDependency, DetectedFile


class PythonAdapter:
    def analyze(
        self,
        files: list[DetectedFile],
        dependencies: list[DetectedDependency] | None = None,
    ) -> dict:
        paths = [file.path.replace("\\", "/").lower() for file in files]
        dependency_names = {
            dependency.name.lower()
            for dependency in dependencies or []
        }

        return {
            "has_pyproject": any(path.endswith("pyproject.toml") for path in paths),
            "has_requirements": any(path.endswith("requirements.txt") for path in paths),
            "has_tests": any(path.startswith("tests/") or "/tests/" in path for path in paths),
            "has_fastapi": "fastapi" in dependency_names,
            "has_flask": "flask" in dependency_names,
            "has_django": "django" in dependency_names,
            "has_pytest": "pytest" in dependency_names or any("test_" in path for path in paths),
            "likely_project_type": self._detect_likely_project_type(paths, dependency_names),
        }

    def _detect_likely_project_type(self, paths: list[str], dependency_names: set[str]) -> str:
        if "fastapi" in dependency_names:
            return "FastAPI Application"

        if "flask" in dependency_names:
            return "Flask Application"

        if "django" in dependency_names:
            return "Django Application"

        if any(path.startswith("tests/") or "/tests/" in path for path in paths):
            return "Python Library/Tool"

        if any(path.endswith("pyproject.toml") for path in paths):
            return "Python Package"

        return "Python Project"