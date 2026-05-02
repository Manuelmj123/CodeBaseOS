from pathlib import Path

from core.result import CodebaseOSResult
from skills.git_analyzer import GitAnalyzer


class ReviewAgent:
    def __init__(
        self,
        root_path: str | Path,
        base_branch: str | None = None,
        output_path: str | Path | None = None,
    ) -> None:
        self.root_path = Path(root_path).resolve()
        self.base_branch = base_branch
        self.output_path = Path(output_path) if output_path else self.root_path / "outputs" / "review.md"

    def run(self) -> CodebaseOSResult:
        try:
            git_analyzer = GitAnalyzer(self.root_path)
            analysis = git_analyzer.analyze_changes(self.base_branch)
            report = self._build_report(analysis)

            self.output_path.parent.mkdir(parents=True, exist_ok=True)
            self.output_path.write_text(report, encoding="utf-8")

            return CodebaseOSResult.ok(
                message=f"Review report generated: {self.output_path}",
                data=analysis,
            )

        except Exception as ex:
            return CodebaseOSResult.fail(
                message="Review agent failed.",
                errors=[str(ex)],
            )

    def _build_report(self, analysis: dict) -> str:
        changed_files = analysis.get("changed_files", [])
        risk_flags = analysis.get("risk_flags", [])
        recent_commits = analysis.get("recent_commits", [])

        lines: list[str] = [
            "# CodebaseOS Review Report",
            "",
            "## Overview",
            "",
            f"- Current Branch: `{analysis.get('branch') or 'unknown'}`",
            f"- Base Branch: `{analysis.get('base_branch') or 'working tree'}`",
            f"- Changed Files: `{len(changed_files)}`",
            "",
            "## Risk Flags",
            "",
        ]

        if risk_flags:
            for flag in risk_flags:
                lines.append(f"- {flag}")
        else:
            lines.append("- No major risk flags detected.")

        lines.extend(
            [
                "",
                "## Changed Files",
                "",
            ]
        )

        if changed_files:
            for file in changed_files:
                lines.append(f"- `{file}`")
        else:
            lines.append("- No changed files detected.")

        lines.extend(
            [
                "",
                "## Diff Summary",
                "",
            ]
        )

        diff_summary = analysis.get("diff_summary")

        if diff_summary:
            lines.extend(
                [
                    "```txt",
                    diff_summary,
                    "```",
                ]
            )
        else:
            lines.append("- No diff summary available.")

        lines.extend(
            [
                "",
                "## Recent Commits",
                "",
            ]
        )

        if recent_commits:
            for commit in recent_commits:
                lines.append(f"- `{commit}`")
        else:
            lines.append("- No recent commits found.")

        lines.extend(
            [
                "",
                "## Suggested Review Focus",
                "",
            ]
        )

        lines.extend(self._build_review_focus(changed_files, risk_flags))

        return "\n".join(lines).strip() + "\n"

    def _build_review_focus(self, changed_files: list[str], risk_flags: list[str]) -> list[str]:
        focus_items: list[str] = []

        if not changed_files:
            return ["- Nothing to review yet."]

        if "Dependency files changed" in risk_flags:
            focus_items.append("- Verify package updates do not introduce breaking changes.")

        if "Docker configuration changed" in risk_flags:
            focus_items.append("- Confirm Docker services, ports, volumes, and environment variables still work locally.")

        if "CI/CD pipeline files changed" in risk_flags:
            focus_items.append("- Validate pipeline syntax and confirm build/test/deploy stages still run correctly.")

        if "Database migration files changed" in risk_flags:
            focus_items.append("- Review migration safety, rollback behavior, and production data impact.")

        if "Configuration files changed" in risk_flags:
            focus_items.append("- Confirm no secrets were committed and environment-specific settings are correct.")

        if "Large change set detected" in risk_flags:
            focus_items.append("- Split the review by feature area to avoid missing regressions.")

        if not focus_items:
            focus_items.append("- Review business logic, test coverage, and edge cases for the changed files.")

        return focus_items