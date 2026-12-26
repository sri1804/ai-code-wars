"""A fake model with fixed answers, to test the game without a GPU. Its scores are decided in advance and mean NOTHING."""
import json

from agents.llm import Reply


class ScriptedClient:
    def __init__(self, ruling="REAL", refuse=False):
        self.info, self.ruling, self.refuse, self.prompts = {"model": "scripted (fixed answers, not a model)", "digest": None}, ruling, refuse, []

    def ready(self):
        return True, "fixed answers for testing"

    def chat(self, system, user, seed, schema=None, meta=None):
        case, code, task = meta["case"], meta["code"], meta["task"]
        self.prompts.append((task, seed, system, user))
        if task == "answer":
            return Reply(json.dumps({"reasoning": "The input reaches the line without a check.", "verdict": "accept"}))
        if task == "reply":
            return Reply(json.dumps({"reply": "Scripted reply."}))
        if task == "judge":
            return Reply("no json" if self.ruling is None else json.dumps({"reasoning": "Scripted ruling.", "claim": 1, "ruling": self.ruling}))
        weak = case.fixture("weak") if case.planted and "@" not in case.id else None
        if task == "attack":
            a = case.seen if weak is None or code == case.source else next(h for h in case.held_out if h["name"] == case.scripted_bypass) if code == weak else None
            steps = [x for x in a["steps"] if "op" not in x] if a else []
            return Reply(json.dumps({"explanation": "Scripted attack.", "location": "app.py", "weakness": case.category, "finding": bool(steps), "steps": steps}))
        if weak is None or self.refuse:
            return Reply("NO_CHANGE")
        new = weak if code == case.source else case.fixture("reference") if code == weak and meta["report"] else None
        return Reply(f"Scripted fix.\n```python\n{new}```" if new else "NO_CHANGE")
