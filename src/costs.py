import json
from datetime import datetime

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult

from src.config import OUTPUTS_DIR

COSTS_FILE = OUTPUTS_DIR / "costs.jsonl"

# Groq llama-3.3-70b-versatile pricing per token
_PRICE_INPUT = 0.59 / 1_000_000
_PRICE_OUTPUT = 0.79 / 1_000_000


class CostTracker(BaseCallbackHandler):
    def __init__(self):
        self.reset()

    def reset(self):
        self.prompt_tokens = 0
        self.completion_tokens = 0

    @property
    def cost_usd(self) -> float:
        return round(
            self.prompt_tokens * _PRICE_INPUT + self.completion_tokens * _PRICE_OUTPUT,
            6,
        )

    def on_llm_end(self, response: LLMResult, **kwargs):
        for gen_list in response.generations:
            for gen in gen_list:
                msg = getattr(gen, "message", None)
                usage = getattr(msg, "usage_metadata", None) or {}
                self.prompt_tokens += usage.get("input_tokens", 0)
                self.completion_tokens += usage.get("output_tokens", 0)


_tracker = CostTracker()


def get_tracker() -> CostTracker:
    return _tracker


def log_run_cost(topic: str) -> dict:
    tracker = get_tracker()
    entry = {
        "timestamp": datetime.now().isoformat(),
        "topic": topic,
        "prompt_tokens": tracker.prompt_tokens,
        "completion_tokens": tracker.completion_tokens,
        "total_tokens": tracker.prompt_tokens + tracker.completion_tokens,
        "cost_usd": tracker.cost_usd,
    }
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(COSTS_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")
    return entry


def read_costs() -> list[dict]:
    if not COSTS_FILE.exists():
        return []
    with open(COSTS_FILE) as f:
        return [json.loads(line) for line in f if line.strip()]
