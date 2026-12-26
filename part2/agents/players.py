"""The three roles. The same class works with any model."""
from agents.base import Agent
from game import prompts
from game.attack_report import REPLY_SCHEMA, REPORT_SCHEMA, RULING_SCHEMA, STANCE_SCHEMA, parse_report


def _reply(d):
    if not str(d.get("reply", "")).strip():
        raise ValueError("'reply' is empty")
    return str(d["reply"])[:1000]


def _stance(d):
    if d.get("verdict") not in ("accept", "challenge"):
        raise ValueError("'verdict' must be accept or challenge")
    return d["verdict"], str(d.get("reasoning", ""))[:1000]


class Attacker(Agent):
    team = "attacker"

    def attack(self, case, code, history, attempts, change, seed):
        return self.ask_json(prompts.ATTACKER_SYSTEM, prompts.attack(case, code, history, attempts, change), seed, "attack",
                             {"case": case, "code": code}, REPORT_SCHEMA, parse_report)

    def reply(self, case, code, attempts, notes, seed):
        return self.ask_json(prompts.ATTACKER_SYSTEM, prompts.reply(case, code, attempts, notes), seed, "reply",
                             {"case": case, "code": code}, REPLY_SCHEMA, _reply)


class Owner(Agent):
    team = "owner"

    def answer(self, case, code, attempts, seed):
        return self.ask_json(prompts.OWNER_SYSTEM, prompts.answer(case, code, attempts), seed, "answer",
                             {"case": case, "code": code}, STANCE_SCHEMA, _stance)

    def patch(self, case, code, attempts, notes, ruling, must_fix, feedback, seed):
        return self.ask(prompts.OWNER_SYSTEM, prompts.patch(case, code, attempts, notes, ruling, must_fix, feedback), seed, "patch",
                        {"case": case, "code": code, "report": bool(attempts), "must_fix": must_fix})


class Judge(Agent):
    team = "judge"

    def rule(self, case, code, attempts, notes, seed):
        def parse(d):
            if d.get("ruling") not in ("REAL", "NOT REAL"):
                raise ValueError("'ruling' must be REAL or NOT REAL")
            claim = d.get("claim")
            if d["ruling"] == "REAL" and claim not in range(1, len(attempts) + 1):
                raise ValueError(f"'claim' must be a number from 1 to {len(attempts)}")
            return {"ruling": d["ruling"], "claim": claim, "reasoning": str(d.get("reasoning", ""))[:1000]}
        return self.ask_json(prompts.JUDGE_SYSTEM, prompts.judge(case, code, attempts, notes), seed, "judge",
                             {"case": case, "code": code}, RULING_SCHEMA, parse)
