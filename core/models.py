from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class DetectedFile:
    path: str
    type: str


@dataclass
class DetectedDependency:
    name: str
    source: str
    version: str | None = None


@dataclass
class DetectedService:
    name: str
    type: str
    path: str | None = None
    metadata: dict = field(default_factory=dict)


@dataclass
class ArchitectureNode:
    id: str
    label: str
    type: str


@dataclass
class ArchitectureEdge:
    source: str
    target: str
    label: str | None = None


@dataclass
class ProjectScanResult:
    root_path: Path
    project_name: str
    detected_languages: list[str] = field(default_factory=list)
    detected_frameworks: list[str] = field(default_factory=list)
    detected_files: list[DetectedFile] = field(default_factory=list)
    detected_dependencies: list[DetectedDependency] = field(default_factory=list)
    detected_services: list[DetectedService] = field(default_factory=list)
    architecture_nodes: list[ArchitectureNode] = field(default_factory=list)
    architecture_edges: list[ArchitectureEdge] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)