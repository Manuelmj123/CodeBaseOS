from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from agents.architecture_agent import ArchitectureAgent
from agents.debugging_agent import DebuggingAgent
from agents.diagram_agent import DiagramAgent
from agents.review_agent import ReviewAgent
from skills.dependency_mapper import DependencyMapper
from skills.docker_detector import DockerDetector
from skills.pipeline_detector import PipelineDetector
from skills.project_detector import ProjectDetector
from skills.repo_scanner import RepoScanner

mcp = FastMCP("CodebaseOS")


def _resolve_root(root_path: str | None = None) -> Path:
    return Path(root_path or ".").resolve()


@mcp.tool()
def scan_repo(root_path: str | None = None) -> dict[str, Any]:
    root = _resolve_root(root_path)

    scanner = RepoScanner(root)
    files = scanner.scan()

    detector = ProjectDetector()
    dependency_mapper = DependencyMapper(root)
    docker_detector = DockerDetector(root)
    pipeline_detector = PipelineDetector(root)

    languages = detector.detect_languages(files)
    frameworks = detector.detect_frameworks(files)
    dependencies = dependency_mapper.map_dependencies(files)
    services = docker_detector.detect_services(files)
    pipelines = pipeline_detector.detect_pipelines(files)

    return {
        "root_path": str(root),
        "project_type": detector.detect_project_type(files),
        "files_scanned": len(files),
        "dependencies_detected": len(dependencies),
        "services_detected": len(services),
        "pipelines_detected": len(pipelines),
        "languages": languages,
        "frameworks": frameworks,
        "important_files": [
            {"path": file.path, "type": file.type}
            for file in files
            if file.type != "unknown"
        ][:100],
    }


@mcp.tool()
def explain_architecture(root_path: str | None = None) -> dict[str, Any]:
    root = _resolve_root(root_path)
    result = ArchitectureAgent(root).run()

    return {
        "success": result.success,
        "message": result.message,
        "errors": result.errors,
        "warnings": result.warnings,
        "output_path": str(root / "outputs" / "architecture.md"),
    }


@mcp.tool()
def generate_diagram(root_path: str | None = None) -> dict[str, Any]:
    root = _resolve_root(root_path)
    result = DiagramAgent(root).run()

    return {
        "success": result.success,
        "message": result.message,
        "errors": result.errors,
        "warnings": result.warnings,
        "output_path": str(root / "outputs" / "diagram.mmd"),
    }


@mcp.tool()
def review_changes(root_path: str | None = None, base_branch: str | None = None) -> dict[str, Any]:
    root = _resolve_root(root_path)
    result = ReviewAgent(root, base_branch=base_branch).run()

    return {
        "success": result.success,
        "message": result.message,
        "errors": result.errors,
        "warnings": result.warnings,
        "output_path": str(root / "outputs" / "review.md"),
    }


@mcp.tool()
def debug_environment(root_path: str | None = None) -> dict[str, Any]:
    root = _resolve_root(root_path)
    result = DebuggingAgent(root).run()

    return {
        "success": result.success,
        "message": result.message,
        "errors": result.errors,
        "warnings": result.warnings,
        "output_path": str(root / "outputs" / "debug.md"),
    }


if __name__ == "__main__":
    mcp.run()