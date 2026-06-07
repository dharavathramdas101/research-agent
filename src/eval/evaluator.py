import json

from src.llm import get_chat_model

_PROMPT = """You are evaluating the quality of an AI-generated research report.

Topic: {topic}

Report:
{report}

Score this report on each dimension from 1 to 5:
- completeness: Does it fully cover the topic?
- structure: Clear sections, logical flow?
- citations: Are sources referenced?
- insight: Analysis beyond just facts?
- overall: Overall quality score

Return ONLY valid JSON, no explanation:
{{"completeness": <1-5>, "structure": <1-5>, "citations": <1-5>, "insight": <1-5>, "overall": <1-5>, "feedback": "<one sentence summary>"}}
"""


def evaluate_report(topic: str, report: str) -> dict:
    prompt = _PROMPT.format(topic=topic, report=report[:3000])
    try:
        response = get_chat_model(temperature=0).invoke(prompt)
        content = response.content.strip()
        start = content.find("{")
        end = content.rfind("}") + 1
        scores = json.loads(content[start:end])
    except Exception as exc:
        scores = {
            "completeness": 0,
            "structure": 0,
            "citations": 0,
            "insight": 0,
            "overall": 0,
            "feedback": f"Evaluation failed: {exc}",
        }
    scores["topic"] = topic
    return scores
