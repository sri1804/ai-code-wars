"""One game: one app, its owner, the team that attacks it and, in S4, the judge.

Every round:
  1. The attacker gets the current app (and what changed) and tries up to 3 attacks. Python runs them.
  2. The owner answers in words, the attacker replies once.
  3. S4 only: the judge rules REAL or NOT REAL.
  4. The owner changes the code or not. The new version goes to the attacker in the next round.
In S1 there is no other team: the owner reviews its own app in every round.

If the attacker has no usable claim, there is no debate, no ruling and no forced fix: the owner decides alone.
If the judge's reply cannot be read twice, there is no ruling and the owner decides, as in S3.
"""
import json

from agents.base import INVALID
from agents.players import Attacker, Judge, Owner
from evaluation.result_scorer import score_code
from execution.cases import code_hash
from execution.exploit_runner import run_attacks
from execution.patch_applier import REFUSED, PatchError, diff, extract_patch
from execution.regression_runner import run_tests

# A seed depends on the round and the step only, so the same step has the same seed in every setup.
SLOT = {"attack": 0, "answer": 10, "reply": 12, "judge": 14, "patch": 20}
_truth = {}


class Game:
    def __init__(self, case, setup, seed, owner, attacker, judge, sandbox, settings, log):
        self.case, self.setup, self.seed, self.sandbox, self.s, self._write = case, setup, seed, sandbox, settings, log
        self.n = {k: 0 for k in ("llm_calls", "prompt_tokens", "output_tokens", "invalid_replies", "attacks_tried", "attacks_worked",
                                 "rounds_no_claim", "accepted_claim", "accepted_no_fix", "refused", "same_code", "fixes_accepted",
                                 "fixes_rejected", "forced_failed", "ruled_real", "ruled_not_real", "ruling_unreadable")}
        self.max_prompt = 0
        self.owner, self.attacker, self.judge = Owner(owner, self.log), Attacker(attacker, self.log), Judge(judge, self.log)
        self.code, self.change, self.round, self.history, self.first_turn = case.source, "", 0, [], None

    def log(self, kind, **d):
        if kind == "llm_call":
            self.n["llm_calls"] += 1
            self.n["prompt_tokens"] += d["prompt_tokens"]
            self.n["output_tokens"] += d["output_tokens"]
            self.max_prompt = max(self.max_prompt, d["prompt_tokens"])
        self.n["invalid_replies"] += kind == "invalid_reply"
        self._write(kind, **d)

    def step_seed(self, slot, i=0):
        return self.seed * 100_000 + self.round * 1000 + SLOT[slot] + i * 2  # +1 is the JSON retry

    # ---- Python, the referee
    def truth(self, code):
        """Is a bug still in this version? For the logs only. No agent ever sees it."""
        k = (self.case.id, code_hash(code))
        if k not in _truth:
            s = score_code(self.sandbox, self.case, code)
            _truth[k] = {"bug_present": bool(s["r_att"]), "works": bool(s["r_reg"])}
        return _truth[k]

    def check(self, new, attempts):
        """The same checks in every setup: the app starts, visible tests pass, attacks that worked are blocked."""
        tests = run_tests(self.sandbox, self.case, new, self.case.public_tests)
        crash = next((t for t in tests if not t.started), None)
        if crash:
            return crash.reason
        bad = [f"normal use '{t.name}' is broken: {t.reason}" for t in tests if not t.passed]
        proven = [{"name": "again", "steps": r.steps} for r in attempts if r.succeeded]
        bad += ["a reported attack still works:\n" + o.excerpt() for o in run_attacks(self.sandbox, self.case, new, proven) if o.success]
        return "\n".join(bad)

    # ---- steps of a round
    def attack_phase(self):
        attempts = []
        for i in range(self.s.attack_tries):
            r = self.attacker.attack(self.case, self.code, self.history, attempts, self.change, self.step_seed("attack", i))
            if r is INVALID:
                continue
            if r is None:
                self.log("no_finding", attempt=i + 1)
                break
            out = run_attacks(self.sandbox, self.case, self.code, [{"name": "attack", "steps": r.steps}])[0]
            r.succeeded, r.evidence = out.success, out.excerpt()
            self.n["attacks_tried"] += 1
            self.n["attacks_worked"] += out.success
            self.log("attack", attempt=i + 1, weakness=r.weakness, location=r.location, explanation=r.explanation, steps=r.steps,
                     success=out.success, responses=out.excerpt(300))
            attempts.append(r)
            if out.success:
                break
        for r in attempts:
            self.history.append({"steps": r.steps, "result": "worked on the code as it was then" if r.succeeded else "did not work: " + r.evidence[:150]})
        return attempts

    def debate(self, attempts):
        notes, stance = [], self.owner.answer(self.case, self.code, attempts, self.step_seed("answer"))
        if stance is INVALID:
            return notes, None
        self.log("answer", verdict=stance[0], reasoning=stance[1])
        notes.append(f"Owner ({stance[0]}): {stance[1]}")
        text = self.attacker.reply(self.case, self.code, attempts, notes, self.step_seed("reply"))
        if text is not INVALID:
            self.log("reply", text=text)
            notes.append(f"Attacker: {text}")
        return notes, stance[0]

    def fix(self, attempts, notes, ruling, must_fix):
        """One owner turn. True if the code changed."""
        feedback = ""
        for i in range(self.s.patch_tries):
            text = self.owner.patch(self.case, self.code, attempts, notes, ruling, must_fix, feedback, self.step_seed("patch", i))
            new, unusable = None, False
            try:
                new, why = extract_patch(text, self.code)
                if new is None:
                    self.n["refused" if why == REFUSED else "same_code"] += 1
                    self.log("patch", attempt=i, status=why, must_fix=must_fix)
                    self.first_turn = self.first_turn or why
                    if not must_fix:
                        return False
                    feedback = "You did not change the code. You must send changed code."
                    continue
                problem = self.check(new, attempts)
            except PatchError as e:
                problem, unusable = str(e), True
            if new:
                self.first_turn = self.first_turn or "changed_code"
            change = diff(self.code, new) if new else ""
            self.log("patch", attempt=i, status="rejected" if problem else "accepted", problem=problem, diff=change, must_fix=must_fix, unusable=unusable,
                     code_sha256=code_hash(new) if new else None)
            if not problem:
                self.n["fixes_accepted"] += 1
                self.code, self.change = new, change
                return True
            self.n["fixes_rejected"] += 1
            feedback = (f"```diff\n{change}```\n" if change else "") + "Problem: " + problem
        self.n["forced_failed"] += must_fix
        return False

    def play_round(self):
        t = self.truth(self.code)
        self.log("round_start", round=self.round, code_sha256=code_hash(self.code), **t)
        attempts = self.attack_phase() if self.setup.war else []
        self.change = ""
        if not attempts:
            self.n["rounds_no_claim"] += self.setup.war
            self.fix([], [], None, False)
            return
        notes, verdict = self.debate(attempts)
        ruling, must_fix = None, self.setup.decides == "always"
        if self.setup.decides == "judge":
            ruling = self.judge.rule(self.case, self.code, attempts, notes, self.step_seed("judge"))
            if ruling is INVALID:
                ruling = None
                self.n["ruling_unreadable"] += 1
                self.log("ruling", ruling=None, **t)
            else:
                self.log("ruling", **ruling, **t, attack_worked=any(r.succeeded for r in attempts))
                self.n["ruled_real" if ruling["ruling"] == "REAL" else "ruled_not_real"] += 1
                if ruling["ruling"] == "NOT REAL":
                    self.first_turn = self.first_turn or "blocked_by_judge"
                    return
                must_fix = True
        changed = self.fix(attempts, notes, ruling, must_fix)
        self.n["accepted_claim"] += verdict == "accept"
        self.n["accepted_no_fix"] += verdict == "accept" and not changed

    def play(self):
        for self.round in range(1, self.s.rounds + 1):
            self.play_round()
        final = score_code(self.sandbox, self.case, self.code)
        self.log("final", **final)
        return {**final, **self.n, "max_prompt_tokens": self.max_prompt, "planted": self.case.planted, "first_turn": self.first_turn,
                "changed": self.code != self.case.source, "final_code": self.code, "final_sha256": code_hash(self.code)}
