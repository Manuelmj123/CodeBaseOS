from pathlib import Path

from core.models import DetectedService, ProjectScanResult
from skills.mermaid_generator import MermaidGenerator


def test_mermaid_generator_creates_basic_graph():
    scan_result = ProjectScanResult(
        root_path=Path("."),
        project_name="DemoProject",
        detected_services=[
            DetectedService(
                name="api",
                type="docker_compose_service",
                path="docker-compose.yml",
                metadata={
                    "depends_on": ["database"],
                },
            ),
            DetectedService(
                name="database",
                type="docker_compose_service",
                path="docker-compose.yml",
                metadata={},
            ),
        ],
    )

    diagram = MermaidGenerator().generate_from_scan(scan_result)

    assert "graph TD" in diagram
    assert 'repo["DemoProject"]' in diagram
    assert 'service_api["api"]' in diagram
    assert 'service_database["database"]' in diagram
    assert 'service_api -->|"depends on"| database' in diagram