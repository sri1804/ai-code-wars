from agents.base import Agent
from debate import prompts
from debate.attack_report import REPLY_SCHEMA, REPORT_SCHEMA, parse_report


class RedAgent(Agent):
    """Sees the source, the app description and the results of its own earlier attacks."""
    team = "red"

    def attack(self, case, code, history, attempts, notes, seed):
        return self.ask_json(prompts.RED_SYSTEM, prompts.red_attack(case, code, history, attempts, "", notes), seed,
                             "red_attack", {"case": case, "code": code}, REPORT_SCHEMA, parse_report)

    def reply(self, case, code, attempts, notes, seed):
        """Debate only. Words, not a new attack, so debate never gets a bigger attack budget."""
        return self.ask_json(prompts.RED_SYSTEM, prompts.red_reply(case, code, attempts, notes), seed,
                             "red_reply", {"case": case, "code": code}, REPLY_SCHEMA, _parse_reply)


def _parse_reply(d):
    if not str(d.get("reply", "")).strip():
        raise ValueError("'reply' is empty")
    return str(d["reply"])[:1000]
