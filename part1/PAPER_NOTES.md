# Notes on the papers

Read from the arXiv HTML version of RvB (2601.19726v1) and the abstract of RedDebate (ICML 2026, PMLR 306:3953-3992). Check these points against the PDFs before you cite them.

## RvB: what the paper did, and what we do

| | RvB code experiment | This project |
|---|---|---|
| Target | One PHP app (Pharmacy Management System 1.0), 10 vulnerabilities | 9 small Flask apps, 3 types |
| Red | CAI agent with Bash, up to 30 turns | One model, sends HTTP requests only, 3 attempts per round plus 1 on the patch |
| Blue | Mini-SWE-Agent, up to 3 retries | One model, rewrites one file, up to 3 retries |
| Model | Gemini 3.0 Flash | Qwen2.5-Coder 7B, Q4_K_M, local |
| Rounds | Up to 5, stops after 3 with no change | Up to 5, stops after 2 with no progress |
| Baseline | Cooperative multi-agent system | Conditions A, B, C and E |
| Reported result | 90% DSR by round 5, 0% service disruption | No clear debate effect in v3, see README |

So this is an **adaptation, not an exact replication**.

## Weak points in RvB that this project addresses

1. **FDSR is described in two ways.** The text says it counts attacks that fail only because the service broke. The formula counts every failed attack, including real fixes. We use the formula, because the paper also says SDR = FDSR - TDSR, and that only works with the formula.
2. **One app, ten bugs.** With 10 cases, 90% means 9 fixed. By the Wilson method, the 95% interval is about 60% to 98%. We report intervals and repeat with several seeds.
3. **The attacker re-runs its own exploit to check the fix.** A patch that blocks only that payload can pass. We add hidden attack variants and a "crossfire" test, where every successful attack from any condition is fired at every final version.
4. **No separate test of the debate idea.** RvB has no debate step. That is our addition, and D minus E measures it.

## Changes to the original plan, and why

1. **Added condition E.** Plan conditions A to D had no "attack, test, patch" loop without debate. That loop is what RvB does, so the main question could not be answered.
2. **PyGoat's labs, not the main PyGoat site.** In the version checked (commit 2aa4cc14f251, 1 Nov 2026) the vulnerable code sits in separate small Flask apps under `dockerized_labs/`. The main site no longer holds it.
3. **PyGoat's own Docker setup is not used.** It gives containers access to the host's Docker control socket. Code written by an AI should never have that. Our containers have no network, no host files and no root.
4. **Hints removed.** PyGoat's code has comments such as "Vulnerable SQL query construction (intentional)", which give Blue the answer. We removed them, replaced the HTML pages with short JSON replies, and planted random secrets.
5. **Regression tests must pass on the original app.** Otherwise a test that fails because of the bug itself would count against a good patch.
6. **Reasoning before verdict.** In the first real test match, Blue explained that a claim was wrong but still chose "accept", because the verdict came first in the reply. Both teams now explain first and decide second. This was changed before the pilot, and the test matches are not part of the results.
7. **Hidden and visible tests are separate.** Blue sees a few basic tests in D and E. The final score also uses hidden ones.
8. **No execution gate (since v2).** In the pilot, Blue could patch only after a successful attack. See `pilot_v1/README.md` and `PROTOCOL.md`.

## What you may and may not claim

- You may say: "We adapted RvB's loop to Python/Flask targets and measured the effect of a debate step."
- Do not say that you invented red-blue code hardening. Do not say that debate helps or hurts unless the whole D minus E interval is on one side of 0.
- Nine targets can show only large effects. For a paper, add more targets before adding more seeds. New targets give more evidence than repeated runs on the same ones.
