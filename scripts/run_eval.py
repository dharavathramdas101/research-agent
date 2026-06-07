import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from src.config import OUTPUTS_DIR
from src.eval.evaluator import evaluate_report
from src.graph.workflow import run_research

RESULTS_FILE = OUTPUTS_DIR / "eval_results.jsonl"
TOPICS_FILE = Path(__file__).parent.parent / "evals" / "topics.json"


def main():
    with open(TOPICS_FILE) as f:
        topics = json.load(f)

    results = []
    for item in topics:
        topic = item["topic"]
        min_score = item.get("min_score", 3)
        print(f"\nRunning: {topic}")

        try:
            state = run_research(topic)
            report = state.get("report", "")
            scores = evaluate_report(topic, report)
            scores["passed"] = scores.get("overall", 0) >= min_score
            scores["min_score"] = min_score
            results.append(scores)
            status = "PASS" if scores["passed"] else "FAIL"
            print(f"  [{status}] overall={scores['overall']}/5 — {scores['feedback']}")
        except Exception as exc:
            print(f"  [ERROR] {exc}")
            results.append({"topic": topic, "error": str(exc), "passed": False})

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_FILE, "w") as f:
        for r in results:
            f.write(json.dumps(r) + "\n")

    passed = sum(1 for r in results if r.get("passed"))
    print(f"\n{'='*40}")
    print(f"Result: {passed}/{len(results)} passed")
    print(f"Saved to {RESULTS_FILE}")


if __name__ == "__main__":
    main()
