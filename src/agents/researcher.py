from src.llm import get_chat_model
from src.memory.vector_store import save_to_memory, search_memory
from src.tools.reader import read_article
from src.tools.search import search_web


def _unique_results(results: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for result in results:
        url = result.get("url", "").strip()
        if not url or url in seen:
            continue
        seen.add(url)
        unique.append(result)
    return unique


def research_subtask(subtask: str) -> dict:
    errors = []
    past_findings = search_memory(subtask)

    search_results = _unique_results(search_web(subtask, max_results=3))
    if not search_results:
        errors.append(f"No search results found for: {subtask}")

    articles_read = []
    all_content = ""

    for result in search_results:
        full_content = read_article(result["url"])
        content = full_content or result.get("content", "")
        if not content:
            errors.append(f"No readable content for: {result.get('url', '')}")
            continue

        source = {
            "title": result.get("title", "Untitled"),
            "url": result["url"],
            "content": content[:1500],
        }
        articles_read.append(source)
        all_content += f"\n\nSource: {source['title']}\nURL: {source['url']}\n{content[:1200]}"

    if past_findings:
        all_content += "\n\nPast related findings:\n" + "\n".join(past_findings[:3])

    if not all_content.strip():
        return {
            "subtask": subtask,
            "key_points": "No reliable findings were available for this research area.",
            "sources": articles_read,
            "errors": errors,
        }

    prompt = f"""
Research query: "{subtask}"

Article content:
{all_content[:5000]}

Extract 4-5 key findings from this content.
Be specific and factual.
Return as a numbered list.
"""
    try:
        response = get_chat_model(temperature=0).invoke(prompt)
        key_points = response.content.strip()
    except Exception as exc:
        key_points = "Research summary could not be generated."
        errors.append(f"LLM summary failed for '{subtask}': {exc}")

    save_to_memory(
        key_points,
        {
            "subtask": subtask,
            "sources": ", ".join(source["url"] for source in articles_read),
        },
    )

    return {
        "subtask": subtask,
        "key_points": key_points,
        "sources": articles_read,
        "errors": errors,
    }
