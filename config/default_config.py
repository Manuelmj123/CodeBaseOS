DEFAULT_CONFIG = {
    "project": {
        "name": None,
        "root_path": ".",
    },
    "scan": {
        "ignore_dirs": [
            ".git",
            ".venv",
            "venv",
            "node_modules",
            "bin",
            "obj",
            "dist",
            "build",
            "__pycache__",
            ".pytest_cache",
            "codebaseos.egg-info",
            "examples",
        ],
        "max_depth": 8,
    },
    "agents": {
        "architecture": True,
        "diagram": True,
        "review": True,
        "debugging": True,
    },
    "skills": {
        "repo_scanner": True,
        "project_detector": True,
        "dependency_mapper": True,
        "docker_detector": True,
        "git_analyzer": True,
        "mermaid_generator": True,
        "pipeline_detector": True,
    },
    "outputs": {
        "architecture": "outputs/architecture.md",
        "diagram": "outputs/diagram.mmd",
        "review": "outputs/review.md",
        "debug": "outputs/debug.md",
    },
}