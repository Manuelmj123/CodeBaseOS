from pathlib import Path


class FileWriter:
    def write_text(
        self,
        path: str | Path,
        content: str,
        overwrite: bool = True,
    ) -> Path:
        target_path = Path(path).resolve()
        target_path.parent.mkdir(parents=True, exist_ok=True)

        if target_path.exists() and not overwrite:
            return target_path

        target_path.write_text(content, encoding="utf-8")
        return target_path

    def write_empty_file(
        self,
        path: str | Path,
        overwrite: bool = False,
    ) -> Path:
        return self.write_text(path=path, content="", overwrite=overwrite)