"""A fake model with fixed answers, to test the pipeline without a GPU.

It reads the answer files, so its scores are decided in advance and mean NOTHING about
debate or about any model. Reports made from it are marked as such.
"""
import json

from agents.llm import Reply


class ScriptedClient:
    name = "scripted"

    def __init__(self, settings=None):
        self.info = {"model": "scripted (fixed answers, not a model)", "digest": None}

    def ready(self):
        return True, "fixed answers for pipeline testing"

    def chat(self, system, user, seed, schema=None, meta=None):
        case, code, task = meta["case"], meta["code"], meta["task"]
        weak = case.fixture("weak")
        if task == "blue_stance":
            out = {"verdict": "accept", "reasoning": "The input reaches the weak line without a check."}
        elif task == "red_reply":
            out = {"reply": "Scripted answer."}
        elif task.startswith("red"):
            attack = {case.source: case.seen, weak: next(h for h in case.held_out if h["name"] == case.scripted_bypass)}.get(code)
            steps = [s for s in attack["steps"] if "op" not in s] if attack else []
            if attack and len(steps) != len(attack["steps"]):  # cookie tampering, written out by hand
                steps[-1] = {**steps[-1], "cookies": {"role": "admin"}}
            out = {"finding": bool(attack), "weakness": case.category if attack else "", "location": "app.py",
                   "explanation": f"Scripted attack: {attack['name']}" if attack else "", "steps": steps}
        else:
            if code == case.source:
                new = weak
            elif code == weak and meta["report"]:
                new = case.fixture("reference")
            else:
                return Reply("NO_CHANGE")
            return Reply(f"Scripted patch.\n```python\n{new}```")
        return Reply(json.dumps(out))
