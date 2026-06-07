from src.agents import planner


class BadModel:
    def invoke(self, prompt):
        return type("Response", (), {"content": "not json"})()


def test_plan_research_falls_back_on_invalid_json(monkeypatch):
    monkeypatch.setattr(planner, "get_chat_model", lambda temperature=0: BadModel())

    result = planner.plan_research("AI in healthcare")

    assert len(result) == 4
    assert result[0] == "AI in healthcare overview 2026"
