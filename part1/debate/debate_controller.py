"""Plays one match: one target, one condition, one seed. This is protocol v3 (see PROTOCOL.md).

Every round has the same steps in every condition with a Red Team:

    1. Red attacks, up to 3 attempts.
    2. [debate only] Blue argues, Red answers. Words only, no extra attack.
    3. Blue gets ALL attempts, also failed ones, and decides whether to patch.
    4. If the code changed, Red tests the patch once.
    5. Blue gets one chance to revise.

There is no execution gate: Blue has its turn whether Red's attacks worked or not.
The referee tests every attack in every condition, but the agents are told the result only
when condition.execution is true. Patched code carries over from round to round.
"""
import json

from agents.base import INVALID
from agents.blue_agent import BlueAgent
from agents.red_agent import RedAgent
from agents.red_rebuttal import RedRebuttal
from evaluation.result_scorer import score_code
from execution.cases import code_hash
from execution.exploit_runner import run_attacks
from execution.patch_applier import REFUSED, PatchError, diff, extract_patch
from execution.regression_runner import run_tests

# A seed depends on the round and the step, never on how many calls came before it. So D and E
# use the same seeds for the same steps, although D makes extra calls for the debate.
SLOT = {"attack": 0, "stance": 10, "reply": 12, "patch": 20, "retest": 40, "revise": 50}


class Match:
    def __init__(self, case, condition, seed, llm, sandbox, settings, log):
        self.case, self.cond, self.seed, self.sandbox, self.s = case, condition, seed, sandbox, settings
        self._write = log
        self.prompt_tokens = self.output_tokens = self.llm_calls = self.invalid_replies = self.max_prompt = 0
        self.red, self.rebut, self.blue = (cls(llm, self.log) for cls in (RedAgent, RedRebuttal, BlueAgent))
        self.code = case.source
        self.round = 0
        self.refused = self.same_code = self.agreed = self.agreed_no_patch = 0
        self.blue_turns = self.accepted_patches = self.rejected_patches = 0
        self.attacks_tried = self.attacks_worked = 0
        self.reattacks_tried = self.reattacks_worked = 0
        self.successful = {}   # unique successful attacks (ASC)
        self.history = []      # Red's own memory of earlier rounds
        self.notes = []        # the arguments; stays empty without debate

    def log(self, kind, **data):
        if kind == "llm_call":
            self.llm_calls += 1
            self.max_prompt = max(self.max_prompt, data["prompt_tokens"])
            self.prompt_tokens += data["prompt_tokens"]
            self.output_tokens += data["output_tokens"]
        self.invalid_replies += kind == "invalid_reply"
        self._write(kind, **data)

    def step_seed(self, slot, attempt=0):
        return self.seed * 100_000 + self.round * 1000 + SLOT[slot] + attempt * 2  # +1 is the JSON retry

    def argue(self, who, text):
        if self.cond.debate and text:
            self.notes.append(f"{who}: {text}")

    # ---- referee -------------------------------------------------------
    def try_attack(self, report, stage):
        out = run_attacks(self.sandbox, self.case, self.code, [{"name": stage, "steps": report.steps}])[0]
        self.attacks_tried += 1
        if self.code != self.case.source:  # an attack on code that Blue already patched
            self.reattacks_tried += 1
            self.reattacks_worked += out.success
        if out.success:
            self.attacks_worked += 1
            self.successful.setdefault(json.dumps(report.steps, sort_keys=True), {"name": f"red:{stage}", "steps": report.steps})
        self.log("attack", stage=stage, weakness=report.weakness, location=report.location,
                 explanation=report.explanation, steps=report.steps, success=out.success,
                 shown_to_agents=self.cond.execution, responses=out.excerpt(300), code_sha256=code_hash(self.code))
        if self.cond.execution:
            report.succeeded, report.evidence = out.success, out.excerpt()
        return out

    def remember(self, report, out):
        self.history.append({"steps": report.steps, "result": "not tested" if not self.cond.execution else
                             ("worked on the code as it was then" if out.success else "did not work: " + out.excerpt(150))})

    # ---- Red -----------------------------------------------------------
    def attack_phase(self):
        """Up to 3 attempts. Red sees each result before the next try, if the condition shows results."""
        attempts, outs = [], []
        for i in range(self.s.red_attempts):
            report = self.red.attack(self.case, self.code, self.history, attempts, self.notes, self.step_seed("attack", i))
            if report is INVALID:
                continue
            if report is None:
                self.log("no_finding", stage=f"attempt {i + 1}")
                break
            out = self.try_attack(report, f"attempt {i + 1}")
            attempts.append(report)
            outs.append(out)
            if self.cond.execution and out.success:
                break
        for r, o in zip(attempts, outs):
            self.remember(r, o)
        return attempts

    # ---- Blue ----------------------------------------------------------
    def patch(self, attempts, slot):
        """One Blue turn, with up to `patch_retries` corrections. True if the code changed."""
        self.blue_turns += 1
        feedback = ""
        for attempt in range(1 + self.s.patch_retries):
            reply = self.blue.patch(self.case, self.code, attempts, self.notes, feedback, self.step_seed(slot, attempt))
            new = None
            try:
                new, why = extract_patch(reply, self.code)
                if new is None:
                    # Two different things: Blue decided not to patch, or it sent the old code back.
                    # Neither is added to the debate. In v2 it was, and Blue then repeated itself.
                    self.log("patch", turn=slot, attempt=attempt, status=why)
                    self.refused += why == REFUSED
                    self.same_code += why != REFUSED
                    return False
                problem = self.check(new, attempts)
            except PatchError as e:
                problem = str(e)
            change = diff(self.code, new) if new else ""
            self.log("patch", turn=slot, attempt=attempt, status="rejected" if problem else "accepted",
                     problem=problem, diff=change, code_sha256=code_hash(new) if new else None)
            if not problem:
                self.accepted_patches += 1
                self.code = new
                self.argue("Blue, about its patch", reply.split("```")[0].strip()[:600])
                return True
            self.rejected_patches += 1
            feedback = (f"```diff\n{change}```\n" if change else "") + "Problem: " + problem
        return False

    def check(self, new, attempts):
        """Every condition learns if the app does not start. Only execution conditions learn more."""
        tests = run_tests(self.sandbox, self.case, new, self.case.public_tests)
        crash = next((t for t in tests if not t.started), None)
        if crash:
            return crash.reason
        if not self.cond.execution:
            return ""
        problems = [f"normal use '{t.name}' is broken: {t.reason}" for t in tests if not t.passed]
        proven = [{"name": "retest", "steps": r.steps} for r in attempts if r.succeeded]
        for out in run_attacks(self.sandbox, self.case, new, proven):
            if out.success:
                problems.append("a reported attack still works:\n" + out.excerpt())
        return "\n".join(problems)

    # ---- the only part that differs with debate --------------------------
    def debate(self, attempts):
        stance = self.blue.stance(self.case, self.code, attempts, self.notes, self.step_seed("stance"))
        if not stance:
            return None
        self.log("stance", verdict=stance[0], reasoning=stance[1])
        self.argue(f"Blue ({stance[0]})", stance[1])
        reply = self.red.reply(self.case, self.code, attempts, self.notes, self.step_seed("reply"))
        if reply:
            self.log("reply", text=reply)
            self.argue("Red", reply)
        return stance[0]

    # ---- one round -------------------------------------------------------
    def play_round(self):
        """Returns True when the round made progress. The rule is the same with and without debate."""
        if not self.cond.red:
            changed = self.patch([], "patch")
            if changed:
                self.patch([], "revise")
            return changed

        attempts = self.attack_phase()
        if not attempts:
            # Red gave no usable report. While the code is still the original, Blue reviews it alone.
            # Once a patch was accepted, "Red finds nothing" ends the round, so that Blue is not
            # pushed to change code that may already be good. Same rule with and without debate.
            return self.patch([], "patch") if self.code == self.case.source else False
        proven = self.cond.execution and any(r.succeeded for r in attempts)
        agreed = self.cond.debate and self.debate(attempts) == "accept"
        before = self.code
        changed = self.patch(attempts, "patch")
        self.agreed += agreed
        self.agreed_no_patch += agreed and not changed
        if changed:
            retest = self.rebut.test_patch(self.case, self.code, self.history, diff(before, self.code), self.notes,
                                           self.step_seed("retest"))
            if retest is None:
                self.log("no_finding", stage="retest")
            elif retest is not INVALID:
                out = self.try_attack(retest, "retest")
                self.remember(retest, out)
                self.argue("Red, about the patch", retest.explanation)
                self.patch([retest], "revise")
        return changed or proven

    def play(self):
        idle = 0
        while self.round < self.s.max_rounds and idle < self.s.patience:
            self.round += 1
            self.log("round_start", round=self.round, code_sha256=code_hash(self.code))
            idle = 0 if self.play_round() else idle + 1
        final = score_code(self.sandbox, self.case, self.code)
        self.log("final", **final)
        return {
            **final, "rounds": self.round, "blue_turns": self.blue_turns, "accepted_patches": self.accepted_patches,
            "rejected_patches": self.rejected_patches, "refused": self.refused, "same_code": self.same_code,
            "agreed": self.agreed, "agreed_no_patch": self.agreed_no_patch, "invalid_replies": self.invalid_replies,
            "llm_calls": self.llm_calls, "max_prompt_tokens": self.max_prompt, "prompt_tokens": self.prompt_tokens, "output_tokens": self.output_tokens,
            "reattacks_tried": self.reattacks_tried, "reattacks_worked": self.reattacks_worked,
            "attacks_tried": self.attacks_tried, "attacks_worked": self.attacks_worked,
            "asc": len(self.successful), "red_attacks": list(self.successful.values()),
            "changed": self.code != self.case.source, "final_code": self.code,
            "original_sha256": self.case.sha256, "final_sha256": code_hash(self.code),
        }
