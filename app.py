import time

import streamlit as st

from src.config import ConfigError, get_settings
from src.costs import read_costs
from src.graph.workflow import run_research
from src.report.generator import save_markdown, save_pdf


st.set_page_config(page_title="AI Research Agent", layout="wide")

st.title("AI Research Agent")
st.caption("LangGraph • Groq • Tavily • ChromaDB • Redis • Celery • FastAPI • Docker")

with st.sidebar:
    st.header("Status")
    try:
        get_settings()
        st.success("Configuration loaded")
    except ConfigError as exc:
        st.error(str(exc))
        st.stop()

    st.divider()
    st.header("Cost Monitor")
    _costs = read_costs()
    if _costs:
        _total = sum(e.get("cost_usd", 0) for e in _costs)
        _tokens = sum(e.get("total_tokens", 0) for e in _costs)
        st.metric("Total runs", len(_costs))
        st.metric("Total tokens", f"{_tokens:,}")
        st.metric("Total spend", f"${_total:.4f}")
    else:
        st.caption("No runs yet.")

for key, default in [
    ("result", None),
    ("report", ""),
    ("topic_done", ""),
    ("elapsed", 0.0),
    ("subtasks", []),
    ("md_path", None),
    ("pdf_path", None),
]:
    if key not in st.session_state:
        st.session_state[key] = default

topic = st.text_input("Research Topic", placeholder="e.g. AI in healthcare 2026")
run_btn = st.button("Start Research", type="primary", use_container_width=True)

if run_btn:
    if not topic.strip():
        st.warning("Enter a research topic first.")
        st.stop()

    status_box = st.empty()
    progress = st.progress(0)

    try:
        status_box.info("Planning research...")
        progress.progress(10)

        start = time.time()
        with st.spinner("Agents working..."):
            result = run_research(topic.strip())
        elapsed = time.time() - start

        progress.progress(100)

        report = result.get("report", "")
        subtasks = result.get("subtasks", [])

        st.session_state.result = result
        st.session_state.report = report
        st.session_state.topic_done = topic.strip()
        st.session_state.elapsed = elapsed
        st.session_state.subtasks = subtasks
        st.session_state.md_path = save_markdown(report, topic.strip())
        st.session_state.pdf_path = save_pdf(report, topic.strip())
        st.session_state.had_errors = bool(result.get("errors"))
        st.rerun()

    except Exception as exc:
        st.error(f"Error: {exc}")
        st.exception(exc)
        st.stop()

if st.session_state.result is not None:
    result = st.session_state.result
    report = st.session_state.report
    elapsed = st.session_state.elapsed
    subtasks = st.session_state.subtasks

    if st.session_state.get("had_errors"):
        st.warning("Research completed with warnings.")
    else:
        st.success(f"Research complete in {elapsed:.1f} seconds.")

    st.divider()
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("Agent Activity")
        lines = ["**Research completed:**", "", "Planning complete"]
        lines.extend(f"Researched: {s}" for s in subtasks)
        lines.append("Report written")
        st.markdown("\n\n".join(lines))

    with col_right:
        st.subheader("Research Report")
        st.markdown(report or "_No report generated._")

    if result.get("errors"):
        with st.expander("Warnings"):
            for error in result["errors"]:
                st.warning(error)

    st.divider()
    col_md, col_pdf = st.columns(2)

    with col_md:
        if st.session_state.md_path:
            with open(st.session_state.md_path, "r", encoding="utf-8") as f:
                st.download_button(
                    "Download Markdown",
                    f.read(),
                    file_name="report.md",
                    mime="text/markdown",
                    use_container_width=True,
                )

    with col_pdf:
        if st.session_state.pdf_path:
            with open(st.session_state.pdf_path, "rb") as f:
                st.download_button(
                    "Download PDF",
                    f.read(),
                    file_name="report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("Subtasks researched", len(subtasks))
    c2.metric("Time taken", f"{elapsed:.1f}s")
    c3.metric("Report length", f"{len(report.split())} words")
