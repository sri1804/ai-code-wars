from agents.base import Agent
from debate import prompts
from debate.attack_report import STANCE_SCHEMA


def _parse_stance(d):
    if d.get("verdict") not in ("accept", "challenge"):
        raise ValueError("'verdict' must be accept or challenge")
    return d["verdict"], str(d.get("reasoning", ""))[:1000]


class BlueAgent(Agent):
    """Sees the source and all of Red's attacks, failed ones included. Never sees Red's prompt, history or the hidden tests."""
    team = "blue"

    def stance(self, case, code, attempts, notes, seed):
        """Debate only."""
        return self.ask_json(prompts.BLUE_SYSTEM, prompts.blue_stance(case, code, attempts, notes), seed,
                             "blue_stance", {"case": case, "code": code}, STANCE_SCHEMA, _parse_stance)

    def patch(self, case, code, attempts, notes, feedback, seed):
        return self.ask(prompts.BLUE_SYSTEM, prompts.blue_patch(case, code, attempts, notes, feedback), seed,
                        "blue_patch", {"case": case, "code": code, "report": bool(attempts)})
