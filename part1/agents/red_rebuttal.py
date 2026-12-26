from agents.base import Agent
from debate import prompts
from debate.attack_report import REPORT_SCHEMA, parse_report


class RedRebuttal(Agent):
    """Tests Blue's patch once, in every condition with a Red Team.

    With debate, Red also sees the arguments and its explanation goes back to Blue as a rebuttal.
    """
    team = "red"

    def test_patch(self, case, code, history, diff, notes, seed):
        return self.ask_json(prompts.RED_SYSTEM, prompts.red_attack(case, code, history, [], diff, notes), seed,
                             "red_retest", {"case": case, "code": code}, REPORT_SCHEMA, parse_report)
