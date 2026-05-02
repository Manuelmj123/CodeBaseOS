from core.models import DetectedFile


class NodeAdapter:
    def analyze(self, files: list[DetectedFile]) -> dict:
        paths = [file.path.replace("\\", "/").lower() for file in files]

        return {
            "has_package_json": any(path.endswith("package.json") for path in paths),
            "has_vite": any("vite.config." in path for path in paths),
            "has_next": any("next.config." in path for path in paths),
            "has_react": any(path.endswith((".jsx", ".tsx")) for path in paths),
            "has_express_signals": any("server.js" in path or "app.js" in path for path in paths),
            "has_src_folder": any(path.startswith("src/") for path in paths),
            "likely_project_type": self._detect_likely_project_type(paths),
        }

    def _detect_likely_project_type(self, paths: list[str]) -> str:
        if any("next.config." in path for path in paths):
            return "Next.js Application"

        if any("vite.config." in path for path in paths):
            return "Vite Application"

        if any(path.endswith((".jsx", ".tsx")) for path in paths):
            return "React Application"

        if any("server.js" in path or "app.js" in path for path in paths):
            return "Node.js API"

        if any(path.endswith("package.json") for path in paths):
            return "Node.js Project"

        return "Unknown"