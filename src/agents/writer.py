from src.llm import get_chat_model


def write_report(topic: str, findings: list[dict]) -> str:
    findings_text = ""
    source_lines = []
    seen_sources = set()

    for index, finding in enumerate(findings, 1):
        findings_text += f"\nSection {index}: {finding.get('subtask', '')}\n{finding.get('key_points', '')}\n"
        for source in finding.get("sources", []):
            url = source.get("url", "")
            if url and url not in seen_sources:
                seen_sources.add(url)
                source_lines.append(f"- {source.get('title', 'Untitled')}: {url}")

    if not findings_text.strip():
        return f"# Research Report: {topic}\n\nNo findings were available."

    prompt = f"""
You are a professional research writer.

Topic: "{topic}"

Research findings:
{findings_text[:8000]}

Write a comprehensive research report with:
1. Executive Summary
2. Key Findings
3. Analysis and Implications
4. Conclusion

Use markdown formatting.
Be professional and factual.
Do not add information not present in the findings.
"""
    try:
        response = get_chat_model(temperature=0.3).invoke(prompt)
        report = response.content.strip()
    except Exception as exc:
        report = (
            f"# Research Report: {topic}\n\n"
            "Report generation failed, so the raw findings are shown below.\n\n"
            f"{findings_text}\n\n"
            f"Generation error: {exc}"
        )

    if source_lines:
        report += "\n\n## Sources\n" + "\n".join(source_lines)
    return report
