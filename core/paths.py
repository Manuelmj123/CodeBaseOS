from pathlib import Path


def get_project_root(start_path: str | Path | None = None) -> Path:
    current = Path(start_path or Path.cwd()).resolve()

    if current.is_file():
        current = current.parent

    return current


def get_output_dir(root_path: str | Path | None = None) -> Path:
    root = get_project_root(root_path)
    output_dir = root / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def get_template_dir(root_path: str | Path | None = None) -> Path:
    root = get_project_root(root_path)
    return root / "templates"


def get_config_path(root_path: str | Path | None = None) -> Path:
    root = get_project_root(root_path)
    return root / "codebaseos.yaml"