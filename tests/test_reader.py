from src.tools import reader


class FakeResponse:
    content = b"<html><script>bad()</script><body><article>Hello world</article></body></html>"

    def raise_for_status(self):
        return None


def test_read_article_extracts_clean_text(monkeypatch):
    monkeypatch.setattr(reader.requests, "get", lambda *args, **kwargs: FakeResponse())

    text = reader.read_article("https://example.com")

    assert "Hello world" in text
    assert "bad()" not in text


def test_read_article_returns_empty_on_error(monkeypatch):
    def fail(*args, **kwargs):
        raise TimeoutError("timeout")

    monkeypatch.setattr(reader.requests, "get", fail)

    assert reader.read_article("https://example.com") == ""
