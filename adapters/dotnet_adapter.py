from core.models import DetectedFile


class DotNetAdapter:
    def analyze(self, files: list[DetectedFile]) -> dict:
        paths = [file.path.replace("\\", "/").lower() for file in files]

        project_files = [path for path in paths if path.endswith(".csproj")]

        return {
            "project_files": project_files,
            "has_appsettings": any(path.endswith("appsettings.json") for path in paths),
            "has_program_cs": any(path.endswith("program.cs") for path in paths),
            "has_controllers": any("/controllers/" in path for path in paths),
            "has_migrations": any("/migrations/" in path for path in paths),
            "has_worker_service": any("worker" in path and path.endswith(".csproj") for path in paths),
            "likely_project_type": self._detect_likely_project_type(paths),
        }

    def _detect_likely_project_type(self, paths: list[str]) -> str:
        if any("/controllers/" in path for path in paths):
            return "ASP.NET Core Web API"

        if any("worker" in path and path.endswith(".csproj") for path in paths):
            return "Worker Service"

        if any(path.endswith(".cshtml") for path in paths):
            return "ASP.NET MVC/Razor"

        if any(path.endswith(".csproj") for path in paths):
            return ".NET Application"

        return "Unknown"