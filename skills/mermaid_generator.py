from core.models import ArchitectureEdge, ArchitectureNode, DetectedService, ProjectScanResult


class MermaidGenerator:
    def generate_from_scan(self, scan_result: ProjectScanResult) -> str:
        lines: list[str] = [
            "graph TD",
            "",
        ]

        nodes = self._build_nodes(scan_result)
        edges = self._build_edges(scan_result)

        for node in nodes:
            lines.append(f'    {self._safe_id(node.id)}["{node.label}"]')

        if nodes and edges:
            lines.append("")

        for edge in edges:
            source = self._safe_id(edge.source)
            target = self._safe_id(edge.target)

            if edge.label:
                lines.append(f'    {source} -->|"{edge.label}"| {target}')
            else:
                lines.append(f"    {source} --> {target}")

        if len(lines) == 2:
            lines.append('    repo["Repository"]')

        return "\n".join(lines).strip() + "\n"

    def _build_nodes(self, scan_result: ProjectScanResult) -> list[ArchitectureNode]:
        if scan_result.architecture_nodes:
            return scan_result.architecture_nodes

        nodes: list[ArchitectureNode] = [
            ArchitectureNode(
                id="repo",
                label=scan_result.project_name,
                type="repository",
            )
        ]

        for service in scan_result.detected_services:
            nodes.append(
                ArchitectureNode(
                    id=self._service_node_id(service),
                    label=service.name,
                    type=service.type,
                )
            )

        if scan_result.detected_dependencies:
            nodes.append(
                ArchitectureNode(
                    id="dependencies",
                    label="Dependencies",
                    type="dependency_group",
                )
            )

        return nodes

    def _build_edges(self, scan_result: ProjectScanResult) -> list[ArchitectureEdge]:
        if scan_result.architecture_edges:
            return scan_result.architecture_edges

        edges: list[ArchitectureEdge] = []

        for service in scan_result.detected_services:
            edges.append(
                ArchitectureEdge(
                    source="repo",
                    target=self._service_node_id(service),
                    label="contains",
                )
            )

            for dependency_name in self._get_service_dependencies(service):
                edges.append(
                    ArchitectureEdge(
                        source=self._service_node_id(service),
                        target=self._safe_id(dependency_name),
                        label="depends on",
                    )
                )

        if scan_result.detected_dependencies:
            edges.append(
                ArchitectureEdge(
                    source="repo",
                    target="dependencies",
                    label="uses",
                )
            )

        return edges

    def _get_service_dependencies(self, service: DetectedService) -> list[str]:
        depends_on = service.metadata.get("depends_on", [])

        if isinstance(depends_on, dict):
            return list(depends_on.keys())

        if isinstance(depends_on, list):
            return [str(value) for value in depends_on]

        return []

    def _service_node_id(self, service: DetectedService) -> str:
        return self._safe_id(f"service_{service.name}")

    def _safe_id(self, value: str) -> str:
        safe = "".join(character if character.isalnum() else "_" for character in value)
        safe = safe.strip("_")

        if not safe:
            return "node"

        if safe[0].isdigit():
            return f"node_{safe}"

        return safe