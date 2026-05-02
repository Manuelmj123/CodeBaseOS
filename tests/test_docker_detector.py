from skills.docker_detector import DockerDetector
from skills.repo_scanner import RepoScanner


def test_docker_detector_reads_compose_services(tmp_path):
    (tmp_path / "docker-compose.yml").write_text(
        """
services:
  api:
    build: .
    ports:
      - "8080:8080"
    depends_on:
      - database

  database:
    image: mysql:8.4
    ports:
      - "3307:3306"
""",
        encoding="utf-8",
    )

    files = RepoScanner(tmp_path).scan()
    services = DockerDetector(tmp_path).detect_services(files)

    service_names = {service.name for service in services}

    assert "api" in service_names
    assert "database" in service_names