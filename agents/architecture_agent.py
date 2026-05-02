from pathlib import Path

from adapters.dotnet_adapter import DotNetAdapter
from adapters.node_adapter import NodeAdapter
from adapters.python_adapter import PythonAdapter
from core.models import ProjectScanResult
from core.result import CodebaseOSResult
from skills.dependency_mapper import DependencyMapper
from skills.docker_detector import DockerDetector
from skills.pipeline_detector import PipelineDetector
from skills.project_detector import ProjectDetector
from skills.repo_scanner import RepoScanner


class ArchitectureAgent:
    def __init__(self, root_path: str | Path, output_path: str | Path | None = None) -> None:
        self.root_path = Path(root_path).resolve()
        self.output_path = Path(output_path) if output_path else self.root_path / "outputs" / "architecture.md"

    def run(self) -> CodebaseOSResult:
        try:
            scan_result = self.build_scan_result()
            report = self._build_report(scan_result)

            self.output_path.parent.mkdir(parents=True, exist_ok=True)
            self.output_path.write_text(report, encoding="utf-8")

            return CodebaseOSResult.ok(
                message=f"Architecture report generated: {self.output_path}",
                data=scan_result,
                warnings=scan_result.warnings,
            )

        except Exception as ex:
            return CodebaseOSResult.fail(
                message="Architecture agent failed.",
                errors=[str(ex)],
            )

    def build_scan_result(self) -> ProjectScanResult:
        scanner = RepoScanner(self.root_path)
        files = scanner.scan()

        detector = ProjectDetector()
        dependency_mapper = DependencyMapper(self.root_path)
        docker_detector = DockerDetector(self.root_path)

        detected_languages = detector.detect_languages(files)
        detected_frameworks = detector.detect_frameworks(files)
        detected_dependencies = dependency_mapper.map_dependencies(files)
        detected_services = docker_detector.detect_services(files)

        return ProjectScanResult(
            root_path=self.root_path,
            project_name=self.root_path.name,
            detected_languages=detected_languages,
            detected_frameworks=detected_frameworks,
            detected_files=files,
            detected_dependencies=detected_dependencies,
            detected_services=detected_services,
            warnings=[],
        )

    def _build_report(self, scan_result: ProjectScanResult) -> str:
        stack_analysis = self._build_stack_analysis(scan_result)
        pipelines = PipelineDetector(scan_result.root_path).detect_pipelines(scan_result.detected_files)

        lines: list[str] = [
            f"# CodebaseOS Architecture Report: {scan_result.project_name}",
            "",
            "## Overview",
            "",
            f"- Root Path: `{scan_result.root_path}`",
            f"- Files Scanned: `{len(scan_result.detected_files)}`",
            f"- Dependencies Detected: `{len(scan_result.detected_dependencies)}`",
            f"- Services Detected: `{len(scan_result.detected_services)}`",
            f"- Pipelines Detected: `{len(pipelines)}`",
            "",
            "## Detected Languages",
            "",
        ]

        lines.extend(self._format_list(scan_result.detected_languages))

        lines.extend(
            [
                "",
                "## Detected Frameworks and Tools",
                "",
            ]
        )

        lines.extend(self._format_list(scan_result.detected_frameworks))

        lines.extend(
            [
                "",
                "## Stack-Specific Analysis",
                "",
            ]
        )

        lines.extend(self._format_stack_analysis(stack_analysis))

        lines.extend(
            [
                "",
                "## CI/CD Pipelines",
                "",
            ]
        )

        lines.extend(self._format_pipelines(pipelines))

        lines.extend(
            [
                "",
                "## Detected Services",
                "",
            ]
        )

        if scan_result.detected_services:
            for service in scan_result.detected_services:
                lines.extend(
                    [
                        f"### {service.name}",
                        "",
                        f"- Type: `{service.type}`",
                        f"- Source: `{service.path}`",
                    ]
                )

                image = service.metadata.get("image")
                build = service.metadata.get("build")
                ports = service.metadata.get("ports", [])
                depends_on = service.metadata.get("depends_on", [])

                if image:
                    lines.append(f"- Image: `{image}`")

                if build:
                    lines.append(f"- Build: `{build}`")

                if ports:
                    lines.append(f"- Ports: `{', '.join(str(port) for port in ports)}`")

                if depends_on:
                    depends_on_values = list(depends_on.keys()) if isinstance(depends_on, dict) else depends_on
                    lines.append(f"- Depends On: `{', '.join(str(item) for item in depends_on_values)}`")

                lines.append("")
        else:
            lines.append("- No Docker services detected.")

        lines.extend(
            [
                "",
                "## Top Dependencies",
                "",
            ]
        )

        if scan_result.detected_dependencies:
            for dependency in scan_result.detected_dependencies[:50]:
                version = f" `{dependency.version}`" if dependency.version else ""
                lines.append(f"- `{dependency.name}`{version} from `{dependency.source}`")
        else:
            lines.append("- No dependencies detected.")

        lines.extend(
            [
                "",
                "## Important Files",
                "",
            ]
        )

        important_files = [
            file for file in scan_result.detected_files
            if file.type != "unknown"
        ]

        if important_files:
            for file in important_files[:75]:
                lines.append(f"- `{file.path}` — `{file.type}`")
        else:
            lines.append("- No important files detected.")

        return "\n".join(lines).strip() + "\n"

    def _build_stack_analysis(self, scan_result: ProjectScanResult) -> dict:
        analysis: dict = {}

        if "C#" in scan_result.detected_languages:
            analysis[".NET"] = DotNetAdapter().analyze(scan_result.detected_files)

        if "JavaScript/TypeScript" in scan_result.detected_languages:
            analysis["Node.js"] = NodeAdapter().analyze(scan_result.detected_files)

        if "Python" in scan_result.detected_languages:
            analysis["Python"] = PythonAdapter().analyze(
                scan_result.detected_files,
                scan_result.detected_dependencies,
            )

        return analysis

    def _format_stack_analysis(self, stack_analysis: dict) -> list[str]:
        if not stack_analysis:
            return ["- No stack-specific analysis available."]

        lines: list[str] = []

        for stack_name, analysis in stack_analysis.items():
            lines.extend(
                [
                    f"### {stack_name}",
                    "",
                    f"- Likely Project Type: `{analysis.get('likely_project_type', 'Unknown')}`",
                ]
            )

            for key, value in analysis.items():
                if key == "likely_project_type":
                    continue

                label = key.replace("_", " ").title()

                if isinstance(value, list):
                    formatted_value = ", ".join(value) if value else "none"
                    lines.append(f"- {label}: `{formatted_value}`")
                else:
                    lines.append(f"- {label}: `{value}`")

            lines.append("")

        return lines

    def _format_pipelines(self, pipelines: list[dict]) -> list[str]:
        if not pipelines:
            return ["- No CI/CD pipeline files detected."]

        lines: list[str] = []

        for pipeline in pipelines:
            lines.extend(
                [
                    f"### {pipeline.get('name') or 'Unnamed Pipeline'}",
                    "",
                    f"- Provider: `{pipeline.get('provider')}`",
                    f"- Path: `{pipeline.get('path')}`",
                ]
            )

            triggers = pipeline.get("triggers") or []
            jobs = pipeline.get("jobs") or []
            stages = pipeline.get("stages") or []

            lines.append(f"- Triggers: `{', '.join(triggers) if triggers else 'none detected'}`")
            lines.append(f"- Jobs: `{', '.join(jobs) if jobs else 'none detected'}`")
            lines.append(f"- Stages: `{', '.join(stages) if stages else 'none detected'}`")
            lines.append("")

        return lines

    def _format_list(self, values: list[str]) -> list[str]:
        if not values:
            return ["- None detected."]

        return [f"- {value}" for value in values]