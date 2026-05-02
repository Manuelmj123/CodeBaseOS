from skills.pipeline_detector import PipelineDetector
from skills.repo_scanner import RepoScanner


def test_pipeline_detector_detects_github_actions(tmp_path):
    workflow_dir = tmp_path / ".github" / "workflows"
    workflow_dir.mkdir(parents=True)

    (workflow_dir / "ci.yml").write_text(
        """
name: CI
on:
  push:
    branches:
      - main
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - run: echo build
""",
        encoding="utf-8",
    )

    files = RepoScanner(tmp_path).scan()
    pipelines = PipelineDetector(tmp_path).detect_pipelines(files)

    assert len(pipelines) == 1
    assert pipelines[0]["provider"] == "GitHub Actions"
    assert pipelines[0]["name"] == "CI"
    assert "build" in pipelines[0]["jobs"]


def test_pipeline_detector_detects_azure_devops(tmp_path):
    (tmp_path / "azure-pipelines.yml").write_text(
        """
trigger:
  - main

stages:
  - stage: Build
    jobs:
      - job: BuildJob
        steps:
          - script: echo build
""",
        encoding="utf-8",
    )

    files = RepoScanner(tmp_path).scan()
    pipelines = PipelineDetector(tmp_path).detect_pipelines(files)

    assert len(pipelines) == 1
    assert pipelines[0]["provider"] == "Azure DevOps"
    assert "Build" in pipelines[0]["stages"]