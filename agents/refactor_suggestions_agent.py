from pathlib import Path

from core.result import CodebaseOSResult
from skills.repo_scanner import RepoScanner


class RefactorSuggestionsAgent:

    def __init__(self, root_path: str):
        self.root_path = Path(root_path)

    def run(self):

        scanner = RepoScanner(self.root_path)
        files = scanner.scan()

        suggestions = []

        python_files = [
            f for f in files
            if f.path.endswith(".py")
        ]

        if len(python_files) > 30:
            suggestions.append(
                "Large Python surface detected. Consider modularizing into subpackages."
            )

        if not any(f.path.endswith("tests") for f in files):
            suggestions.append(
                "No tests folder detected. Consider adding pytest coverage."
            )

        return CodebaseOSResult.ok(
            message="Refactor suggestions generated.",
            data=suggestions
        )