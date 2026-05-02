from pathlib import Path

from agents.architecture_agent import ArchitectureAgent
from core.result import CodebaseOSResult
from skills.mermaid_generator import MermaidGenerator


class DiagramAgent:
    def __init__(self, root_path: str | Path, output_path: str | Path | None = None) -> None:
        self.root_path = Path(root_path).resolve()
        self.output_path = Path(output_path) if output_path else self.root_path / "outputs" / "diagram.mmd"

    def run(self) -> CodebaseOSResult:
        try:
            architecture_agent = ArchitectureAgent(self.root_path)
            scan_result = architecture_agent.build_scan_result()

            generator = MermaidGenerator()
            diagram = generator.generate_from_scan(scan_result)

            self.output_path.parent.mkdir(parents=True, exist_ok=True)
            self.output_path.write_text(diagram, encoding="utf-8")

            return CodebaseOSResult.ok(
                message=f"Mermaid diagram generated: {self.output_path}",
                data={
                    "diagram": diagram,
                    "output_path": str(self.output_path),
                },
            )

        except Exception as ex:
            return CodebaseOSResult.fail(
                message="Diagram agent failed.",
                errors=[str(ex)],
            )