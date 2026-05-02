from skills.repo_scanner import RepoScanner


def test_repo_scanner_detects_python_project(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")
    (tmp_path / "app.py").write_text("print('hello')\n", encoding="utf-8")

    scanner = RepoScanner(tmp_path)
    files = scanner.scan()

    file_types = {file.type for file in files}

    assert "python_project" in file_types
    assert "python_source" in file_types


def test_repo_scanner_ignores_node_modules(tmp_path):
    node_modules = tmp_path / "node_modules"
    node_modules.mkdir()

    (node_modules / "ignored.js").write_text("console.log('ignore')", encoding="utf-8")
    (tmp_path / "main.py").write_text("print('keep')", encoding="utf-8")

    scanner = RepoScanner(tmp_path)
    files = scanner.scan()

    paths = {file.path.replace("\\", "/") for file in files}

    assert "main.py" in paths
    assert "node_modules/ignored.js" not in paths