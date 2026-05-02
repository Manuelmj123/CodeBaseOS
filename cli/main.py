import argparse
import shutil
from pathlib import Path

from adapters.dotnet_adapter import DotNetAdapter
from adapters.node_adapter import NodeAdapter
from adapters.python_adapter import PythonAdapter
from agents.architecture_agent import ArchitectureAgent
from agents.debugging_agent import DebuggingAgent
from agents.diagram_agent import DiagramAgent
from agents.review_agent import ReviewAgent
from core.file_writer import FileWriter
from core.logging import configure_logging
from skills.claude_setup_generator import ClaudeSetupGenerator
from skills.dependency_mapper import DependencyMapper
from skills.pipeline_detector import PipelineDetector
from skills.project_detector import ProjectDetector
from skills.repo_scanner import RepoScanner
from agents.refactor_suggestions_agent import RefactorSuggestionsAgent

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="codebaseos",
        description="CodebaseOS: an agent-powered workspace for understanding and operating on codebases.",
    )

    parser.add_argument(
        "--root",
        default=".",
        help="Path to the repository root. Defaults to the current directory.",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging.",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    init_parser = subparsers.add_parser(
        "init",
        help="Initialize CodebaseOS configuration in the target repository.",
    )

    init_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing CodebaseOS files.",
    )

    claude_setup_parser = subparsers.add_parser(
        "claude-setup",
        help="Generate Claude agents, commands, and MCP configuration.",
    )

    claude_setup_parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing Claude setup files.",
    )

    subparsers.add_parser(
        "scan",
        help="Scan the repository and print a quick summary.",
    )

    subparsers.add_parser(
        "explain",
        help="Generate an architecture report.",
    )

    subparsers.add_parser(
        "diagram",
        help="Generate a Mermaid architecture diagram.",
    )

    review_parser = subparsers.add_parser(
        "review",
        help="Generate a Git review report.",
    )

    review_parser.add_argument(
        "--base",
        default=None,
        help="Optional base branch to compare against, for example: main or origin/main.",
    )

    subparsers.add_parser(
        "debug",
        help="Generate a local Docker debugging report.",
    )

    subparsers.add_parser(
        "refactor",
        help="Generate refactor suggestions."
    )

    args = parser.parse_args()

    configure_logging(verbose=args.verbose)

    root_path = Path(args.root).resolve()

    if args.command == "init":
        run_init(root_path=root_path, overwrite=args.force)
        return

    if args.command == "claude-setup":
        run_claude_setup(root_path=root_path, overwrite=args.force)
        return

    if args.command == "scan":
        run_scan(root_path)
        return

    if args.command == "explain":
        print_result(ArchitectureAgent(root_path).run())
        return

    if args.command == "diagram":
        print_result(DiagramAgent(root_path).run())
        return

    if args.command == "review":
        print_result(ReviewAgent(root_path, base_branch=args.base).run())
        return

    if args.command == "debug":
        print_result(DebuggingAgent(root_path).run())
        return
    
    if args.command == "refactor":
        print_result(
            RefactorSuggestionsAgent(root_path).run()
        )


def run_init(root_path: Path, overwrite: bool = False) -> None:
    file_writer = FileWriter()

    config_path = root_path / "codebaseos.yaml"
    template_path = Path(__file__).resolve().parent.parent / "templates" / "codebaseos.yaml"

    if not template_path.exists():
        raise FileNotFoundError(f"CodebaseOS template file was not found: {template_path}")

    if config_path.exists() and not overwrite:
        print("")
        print(f"CodebaseOS config already exists: {config_path}")
        print("Use --force to overwrite it.")
        print("")
    else:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(template_path, config_path)

        print("")
        print(f"Created config: {config_path}")
        print("")

    output_keep_path = root_path / "outputs" / ".gitkeep"
    file_writer.write_empty_file(output_keep_path, overwrite=False)

    print(f"Prepared outputs folder: {output_keep_path.parent}")
    print("")
    print("Next steps:")
    print("- Run `codebaseos scan`")
    print("- Run `codebaseos explain`")
    print("- Run `codebaseos claude-setup`")
    print("")


def run_claude_setup(root_path: Path, overwrite: bool = False) -> None:
    generator = ClaudeSetupGenerator(root_path)
    created_files = generator.generate(overwrite=overwrite)

    print("")
    print("Claude setup generated:")
    for file in created_files:
        print(f"- {file}")
    print("")
    print("Generated:")
    print("- Claude agents")
    print("- Claude commands")
    print("- MCP configuration")
    print("")


def run_scan(root_path: Path) -> None:
    scanner = RepoScanner(root_path)
    files = scanner.scan()

    detector = ProjectDetector()
    dependency_mapper = DependencyMapper(root_path)
    pipeline_detector = PipelineDetector(root_path)

    languages = detector.detect_languages(files)
    frameworks = detector.detect_frameworks(files)
    project_type = detector.detect_project_type(files)
    dependencies = dependency_mapper.map_dependencies(files)
    pipelines = pipeline_detector.detect_pipelines(files)
    stack_analysis = build_stack_analysis(languages, files, dependencies)

    print("")
    print("CodebaseOS Scan")
    print("================")
    print(f"Root Path: {root_path}")
    print(f"Project Type: {project_type}")
    print(f"Files Scanned: {len(files)}")
    print(f"Dependencies Detected: {len(dependencies)}")
    print(f"Pipelines Detected: {len(pipelines)}")
    print("")

    print("Detected Languages:")
    if languages:
        for language in languages:
            print(f"- {language}")
    else:
        print("- None detected")

    print("")
    print("Detected Frameworks and Tools:")
    if frameworks:
        for framework in frameworks:
            print(f"- {framework}")
    else:
        print("- None detected")

    print("")
    print("Stack-Specific Analysis:")
    if stack_analysis:
        for stack_name, analysis in stack_analysis.items():
            print(f"- {stack_name}: {analysis.get('likely_project_type', 'Unknown')}")
    else:
        print("- None available")

    print("")
    print("CI/CD Pipelines:")
    if pipelines:
        for pipeline in pipelines:
            print(f"- {pipeline.get('provider')}: {pipeline.get('name')} ({pipeline.get('path')})")
    else:
        print("- None detected")

    print("")
    print("Important Files:")
    important_files = [file for file in files if file.type != "unknown"]

    if important_files:
        for file in important_files[:50]:
            print(f"- {file.path} ({file.type})")
    else:
        print("- None detected")

    print("")


def build_stack_analysis(languages: list[str], files: list, dependencies: list) -> dict:
    analysis: dict = {}

    if "C#" in languages:
        analysis[".NET"] = DotNetAdapter().analyze(files)

    if "JavaScript/TypeScript" in languages:
        analysis["Node.js"] = NodeAdapter().analyze(files)

    if "Python" in languages:
        analysis["Python"] = PythonAdapter().analyze(files, dependencies)

    return analysis


def print_result(result) -> None:
    print("")
    print(result.message)

    if result.warnings:
        print("")
        print("Warnings:")
        for warning in result.warnings:
            print(f"- {warning}")

    if result.errors:
        print("")
        print("Errors:")
        for error in result.errors:
            print(f"- {error}")

    print("")


if __name__ == "__main__":
    main()