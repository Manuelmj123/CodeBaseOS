from skills.dependency_mapper import DependencyMapper
from skills.repo_scanner import RepoScanner


def test_dependency_mapper_reads_package_json(tmp_path):
    (tmp_path / "package.json").write_text(
        """
{
  "dependencies": {
    "express": "^4.18.0"
  },
  "devDependencies": {
    "vite": "^5.0.0"
  }
}
""",
        encoding="utf-8",
    )

    files = RepoScanner(tmp_path).scan()
    dependencies = DependencyMapper(tmp_path).map_dependencies(files)

    names = {dependency.name for dependency in dependencies}

    assert "express" in names
    assert "vite" in names


def test_dependency_mapper_reads_requirements_txt(tmp_path):
    (tmp_path / "requirements.txt").write_text(
        """
fastapi==0.115.0
pytest>=8.0.0
""",
        encoding="utf-8",
    )

    files = RepoScanner(tmp_path).scan()
    dependencies = DependencyMapper(tmp_path).map_dependencies(files)

    names = {dependency.name for dependency in dependencies}

    assert "fastapi" in names
    assert "pytest" in names