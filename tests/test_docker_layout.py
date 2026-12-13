"""Static Docker packaging checks; these run without a Docker daemon."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_copies_knowledge_documents():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert "COPY data/knowledge ./data/knowledge" in dockerfile
    assert list((ROOT / "data" / "knowledge" / "customer").glob("*.txt"))
    assert list((ROOT / "data" / "knowledge" / "employee").glob("*.txt"))


def test_compose_uses_private_env_file_and_persists_runtime_data():
    compose = (ROOT / "compose.yaml").read_text(encoding="utf-8")
    assert "env_file:" in compose
    assert "- .env" in compose
    assert "agentshield-runtime:/app/data/runtime" in compose
    assert "127.0.0.1:8000:8000" in compose


def test_private_environment_file_is_excluded():
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    dockerignore = (ROOT / ".dockerignore").read_text(encoding="utf-8")
    assert ".env" in gitignore
    assert ".env" in dockerignore
