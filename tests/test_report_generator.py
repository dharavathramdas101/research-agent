from pathlib import Path

from src.report import generator


def test_sanitize_filename_removes_unsafe_characters():
    assert generator.sanitize_filename("AI / Healthcare: 2026?") == "AI_Healthcare_2026"


def test_save_markdown_creates_file(monkeypatch):
    reports_dir = Path("outputs/test_reports")
    monkeypatch.setattr(generator, "REPORTS_DIR", reports_dir)

    path = generator.save_markdown("body", "Topic")

    assert path.endswith(".md")
    assert "body" in Path(path).read_text(encoding="utf-8")
