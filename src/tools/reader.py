import requests
from html.parser import HTMLParser


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "nav", "footer", "header", "aside"}:
            self._skip_depth += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "nav", "footer", "header", "aside"} and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data):
        if not self._skip_depth and data.strip():
            self.parts.append(data.strip())


def _extract_text(html: bytes) -> str:
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
        return soup.get_text(separator=" ")
    except Exception:
        parser = _TextExtractor()
        parser.feed(html.decode("utf-8", errors="ignore"))
        return " ".join(parser.parts)


def read_article(url: str, timeout: int = 10, max_chars: int = 3000) -> str:
    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 AI Research Agent"},
            timeout=timeout,
        )
        response.raise_for_status()
    except Exception:
        return ""

    text = _extract_text(response.content)
    text = " ".join(part.strip() for part in text.split() if part.strip())
    return text[:max_chars]
