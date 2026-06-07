from typing import List, TypedDict

from langgraph.graph import END, StateGraph

from src.agents.planner import plan_research
from src.agents.researcher import research_subtask
from src.agents.writer import write_report


class ResearchState(TypedDict):
    topic: str
    subtasks: List[str]
    findings: List[dict]
    sources: List[dict]
    report: str
    status: str
    current_step: str
    errors: List[str]


def planner_node(state: ResearchState) -> ResearchState:
    subtasks = plan_research(state["topic"])
    return {
        **state,
        "subtasks": subtasks,
        "current_step": "planning_complete",
    }


def researcher_node(state: ResearchState) -> ResearchState:
    findings = []
    sources = []
    errors = list(state.get("errors", []))

    for subtask in state["subtasks"]:
        finding = research_subtask(subtask)
        findings.append(finding)
        sources.extend(finding.get("sources", []))
        errors.extend(finding.get("errors", []))

    unique_sources = []
    seen = set()
    for source in sources:
        url = source.get("url", "")
        if url and url not in seen:
            seen.add(url)
            unique_sources.append(source)

    return {
        **state,
        "findings": findings,
        "sources": unique_sources,
        "errors": errors,
        "current_step": "research_complete",
    }


def writer_node(state: ResearchState) -> ResearchState:
    report = write_report(state["topic"], state["findings"])
    return {
        **state,
        "report": report,
        "status": "complete",
        "current_step": "writing_complete",
    }


def build_graph():
    graph = StateGraph(ResearchState)
    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("writer", writer_node)
    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", END)
    return graph.compile()


def run_research(topic: str) -> ResearchState:
    from src.costs import get_tracker, log_run_cost

    get_tracker().reset()
    initial_state: ResearchState = {
        "topic": topic,
        "subtasks": [],
        "findings": [],
        "sources": [],
        "report": "",
        "status": "running",
        "current_step": "starting",
        "errors": [],
    }
    result = build_graph().invoke(initial_state)
    log_run_cost(topic)
    return result
