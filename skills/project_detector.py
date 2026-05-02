from core.models import DetectedFile


class ProjectDetector:
    def detect_languages(self, files: list[DetectedFile]) -> list[str]:
        languages: set[str] = set()

        for file in files:
            if file.type in {"dotnet_project", "csharp_source"}:
                languages.add("C#")

            if file.type in {"node_package", "javascript_source"}:
                languages.add("JavaScript/TypeScript")

            if file.type in {"python_project", "python_source"}:
                languages.add("Python")

        return sorted(languages)

    def detect_frameworks(self, files: list[DetectedFile]) -> list[str]:
        frameworks: set[str] = set()
        paths = [file.path.lower().replace("\\", "/") for file in files]

        if any(path.endswith(".csproj") for path in paths):
            frameworks.add(".NET")

        if any(path.endswith("package.json") for path in paths):
            frameworks.add("Node.js")

        if any(path.endswith("requirements.txt") for path in paths):
            frameworks.add("Python requirements")

        if any(path.endswith("pyproject.toml") for path in paths):
            frameworks.add("Python pyproject")

        if any(path.endswith("docker-compose.yml") or path.endswith("docker-compose.yaml") for path in paths):
            frameworks.add("Docker Compose")

        if any(path.endswith("dockerfile") for path in paths):
            frameworks.add("Docker")

        if any(".github/workflows/" in path for path in paths):
            frameworks.add("GitHub Actions")

        if any(path.endswith("azure-pipelines.yml") or path.endswith("azure-pipelines.yaml") for path in paths):
            frameworks.add("Azure DevOps")

        if any("vite.config." in path for path in paths):
            frameworks.add("Vite")

        if any("next.config." in path for path in paths):
            frameworks.add("Next.js")

        return sorted(frameworks)

    def detect_project_type(self, files: list[DetectedFile]) -> str:
        frameworks = self.detect_frameworks(files)

        if ".NET" in frameworks and "Docker Compose" in frameworks:
            return "dotnet-docker"

        if "Node.js" in frameworks and "Docker Compose" in frameworks:
            return "node-docker"

        if ".NET" in frameworks:
            return "dotnet"

        if "Node.js" in frameworks:
            return "node"

        if "Python requirements" in frameworks or "Python pyproject" in frameworks:
            return "python"

        return "unknown"