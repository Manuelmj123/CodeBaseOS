from pathlib import Path

from core.result import CodebaseOSResult
from skills.docker_detector import DockerDetector
from skills.repo_scanner import RepoScanner


class DebuggingAgent:
    def __init__(self, root_path: str | Path, output_path: str | Path | None = None) -> None:
        self.root_path = Path(root_path).resolve()
        self.output_path = Path(output_path) if output_path else self.root_path / "outputs" / "debug.md"

    def run(self) -> CodebaseOSResult:
        try:
            scanner = RepoScanner(self.root_path)
            files = scanner.scan()

            docker_detector = DockerDetector(self.root_path)
            services = docker_detector.detect_services(files)

            report = self._build_report(services)

            self.output_path.parent.mkdir(parents=True, exist_ok=True)
            self.output_path.write_text(report, encoding="utf-8")

            return CodebaseOSResult.ok(
                message=f"Debugging report generated: {self.output_path}",
                data={
                    "services": services,
                    "output_path": str(self.output_path),
                },
            )

        except Exception as ex:
            return CodebaseOSResult.fail(
                message="Debugging agent failed.",
                errors=[str(ex)],
            )

    def _build_report(self, services: list) -> str:
        lines: list[str] = [
            "# CodebaseOS Debugging Report",
            "",
            "## Overview",
            "",
            f"- Docker Services Detected: `{len(services)}`",
            "",
        ]

        if not services:
            lines.extend(
                [
                    "## Findings",
                    "",
                    "- No Docker services were detected.",
                    "- Add a `docker-compose.yml` file if this repo is expected to run with Docker Compose.",
                ]
            )

            return "\n".join(lines).strip() + "\n"

        lines.extend(
            [
                "## Services",
                "",
            ]
        )

        for service in services:
            metadata = service.metadata or {}

            lines.extend(
                [
                    f"### {service.name}",
                    "",
                    f"- Type: `{service.type}`",
                    f"- Source: `{service.path}`",
                ]
            )

            image = metadata.get("image")
            build = metadata.get("build")
            ports = metadata.get("ports", [])
            environment = metadata.get("environment", {})
            depends_on = metadata.get("depends_on", [])

            if image:
                lines.append(f"- Image: `{image}`")

            if build:
                lines.append(f"- Build: `{build}`")

            if ports:
                lines.append(f"- Ports: `{', '.join(str(port) for port in ports)}`")
            else:
                lines.append("- Ports: `none declared`")

            if depends_on:
                depends_on_values = list(depends_on.keys()) if isinstance(depends_on, dict) else depends_on
                lines.append(f"- Depends On: `{', '.join(str(item) for item in depends_on_values)}`")

            if environment:
                lines.append("- Environment Variables:")

                for key in sorted(environment.keys()):
                    lines.append(f"  - `{key}`")

            lines.append("")

        lines.extend(
            [
                "## Suggested Local Checks",
                "",
                "- Run `docker compose config` to validate the compose file.",
                "- Run `docker compose ps` to confirm services are running.",
                "- Run `docker compose logs --tail=100` to inspect recent errors.",
                "- Confirm exposed ports are not already in use on your machine.",
            ]
        )

        return "\n".join(lines).strip() + "\n"