import json
import re

from src.llm import get_chat_model


def _fallback_queries(topic: str) -> list[str]:
    return [
        f"{topic} overview 2026",
        f"{topic} latest developments 2026",
        f"{topic} challenges limitations risks",
        f"{topic} future trends opportunities",
    ]


def _strip_code_fences(content: str) -> str:
    match = re.search(r"```(?:json)?\s*(.*?)```", content, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return content.strip()


def _parse_queries(content: str) -> list[str]:
    parsed = json.loads(_strip_code_fences(content))
    if not isinstance(parsed, list):
        raise ValueError("Planner did not return a list")

    queries = [str(item).strip() for item in parsed if str(item).strip()]
    if len(queries) < 4:
        raise ValueError("Planner returned fewer than 4 queries")
    return queries[:4]


def plan_research(topic: str) -> list[str]:
    prompt = f"""
You are a research planner.
Given this research topic: "{topic}"

Break it into exactly 4 specific search queries that together cover the topic.
Return ONLY a JSON array of 4 strings.
No explanation. No markdown.
"""
    try:
        response = get_chat_model(temperature=0).invoke(prompt)
        return _parse_queries(response.content)
    except Exception:
        return _fallback_queries(topic)
