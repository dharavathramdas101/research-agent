from src.tools import search


class FakeClient:
    def __init__(self, api_key):
        self.api_key = api_key

    def search(self, **kwargs):
        return {
            "results": [
                {
                    "title": "Title",
                    "url": "https://example.com",
                    "content": "Snippet",
                    "raw_content": "x" * 3000,
                },
                {"title": "No URL"},
            ]
        }


def test_search_web_normalizes_results(monkeypatch):
    monkeypatch.setitem(__import__("sys").modules, "tavily", type("TavilyModule", (), {"TavilyClient": FakeClient}))
    monkeypatch.setattr(
        search,
        "get_settings",
        lambda: type("Settings", (), {"tavily_api_key": "key"})(),
    )

    results = search.search_web("query", max_results=3)

    assert len(results) == 1
    assert results[0]["title"] == "Title"
    assert results[0]["url"] == "https://example.com"
    assert len(results[0]["raw_content"]) == 2000
