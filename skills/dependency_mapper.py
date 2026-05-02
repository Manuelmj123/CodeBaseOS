import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from core.exceptions import SkillError
from core.models import DetectedDependency, DetectedFile


class DependencyMapper:
    def __init__(self, root_path: str | Path) -> None:
        self.root_path = Path(root_path).resolve()

    def map_dependencies(self, files: list[DetectedFile]) -> list[DetectedDependency]:
        dependencies: list[DetectedDependency] = []

        for file in files:
            file_path = self.root_path / file.path

            if not file_path.exists():
                continue

            if file.type == "dotnet_project":
                dependencies.extend(self._read_csproj_dependencies(file_path))

            if file.type == "node_package":
                dependencies.extend(self._read_package_json_dependencies(file_path))

            if file_path.name.lower() == "requirements.txt":
                dependencies.extend(self._read_requirements_dependencies(file_path))

            if file_path.name.lower() == "pyproject.toml":
                dependencies.extend(self._read_pyproject_dependencies(file_path))

        return dependencies

    def _read_csproj_dependencies(self, file_path: Path) -> list[DetectedDependency]:
        dependencies: list[DetectedDependency] = []

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()

            for package_reference in root.iter("PackageReference"):
                name = package_reference.attrib.get("Include")
                version = package_reference.attrib.get("Version")

                if name:
                    dependencies.append(
                        DetectedDependency(
                            name=name,
                            version=version,
                            source=str(file_path.relative_to(self.root_path)),
                        )
                    )

        except ET.ParseError as ex:
            raise SkillError(f"Failed to parse .csproj file: {file_path}") from ex

        return dependencies

    def _read_package_json_dependencies(self, file_path: Path) -> list[DetectedDependency]:
        dependencies: list[DetectedDependency] = []

        try:
            data = json.loads(file_path.read_text(encoding="utf-8"))

            for section in ["dependencies", "devDependencies"]:
                for name, version in data.get(section, {}).items():
                    dependencies.append(
                        DetectedDependency(
                            name=name,
                            version=version,
                            source=str(file_path.relative_to(self.root_path)),
                        )
                    )

        except json.JSONDecodeError as ex:
            raise SkillError(f"Failed to parse package.json file: {file_path}") from ex

        return dependencies

    def _read_requirements_dependencies(self, file_path: Path) -> list[DetectedDependency]:
        dependencies: list[DetectedDependency] = []

        for line in file_path.read_text(encoding="utf-8").splitlines():
            clean_line = line.strip()

            if not clean_line or clean_line.startswith("#"):
                continue

            name, version = self._parse_python_requirement(clean_line)

            dependencies.append(
                DetectedDependency(
                    name=name,
                    version=version,
                    source=str(file_path.relative_to(self.root_path)),
                )
            )

        return dependencies

    def _read_pyproject_dependencies(self, file_path: Path) -> list[DetectedDependency]:
        dependencies: list[DetectedDependency] = []

        content = file_path.read_text(encoding="utf-8")

        for match in re.finditer(r'"([^"]+)([<>=!~]=?.*)?"', content):
            raw_value = match.group(0).strip('"')

            if not raw_value or " " not in raw_value and raw_value.startswith(("http", "file:")):
                continue

            name, version = self._parse_python_requirement(raw_value)

            dependencies.append(
                DetectedDependency(
                    name=name,
                    version=version,
                    source=str(file_path.relative_to(self.root_path)),
                )
            )

        return dependencies

    def _parse_python_requirement(self, value: str) -> tuple[str, str | None]:
        match = re.match(r"^([A-Za-z0-9_.\-]+)\s*([<>=!~].*)?$", value)

        if not match:
            return value, None

        name = match.group(1)
        version = match.group(2)

        return name, version