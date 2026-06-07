from src.config import get_settings


def _normalize_result(item: dict) -> dict:
    raw_content = item.get("raw_content") or ""
    return {
        "title": item.get("title") or "Untitled",
        "url": item.get("url") or "",
        "content": item.get("content") or "",
        "raw_content": raw_content[:2000],
    }


def search_web(query: str, max_results: int = 3) -> list[dict]:
    try:
        from tavily import TavilyClient

        settings = get_settings()
        client = TavilyClient(api_key=settings.tavily_api_key)
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=max(1, min(max_results, 10)),
            include_raw_content=True,
        )
    except Exception:
        return []

    results = []
    for item in response.get("results", []):
        normalized = _normalize_result(item)
        if normalized["url"]:
            results.append(normalized)
    return results
