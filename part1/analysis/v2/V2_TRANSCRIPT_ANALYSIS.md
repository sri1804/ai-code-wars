# AI Code Wars v2: what Blue really did

23 December 2026. Source: the full v2 logs (135 matches, 530 Blue turns). No new GPU run, no rule changed, pilot data not used.

**How it was labelled.** Every version of the code that appears in the logs (122) was tested again with the hidden attacks and normal-use tests. So "bug present" is a test result, not an opinion. The re-test gave the same result as Kaggle for all 135 final versions.

The tables count the **first Blue turn of a round while the bug was really still there**. Rounds in one match are not independent, so treat the counts as a description, not as proof.

## Main points

1. **Agreement did not lead to action.** In D, Blue agreed that the bug was real in 40 rounds and sent no patch in 37 of them.
2. **Part of this was caused by our own code** (see "Known fault"). 25 of those 37 rounds came after round 1, where the fault was active. 12 were in round 1, where it was not.
3. **There was almost no real debate.** Red gave in or agreed in nearly every round, often in Blue's own words.
4. **Blue was wrong every time it rejected a claim in these rounds,** because the bug was there. Red still agreed most of the time, even after its own attack had worked.
5. **v2 cannot show whether debate helps or hurts.**

## The five outcomes

| Outcome | A | B | C | D | E |
|---|---|---|---|---|---|
| Agreed that the bug is real, no patch | - | - | 20 | **37** | - |
| Rejected the claim, no patch (always wrong here) | - | - | 5 | **32** | - |
| No patch (no debate, so no stated view) | 17 | 16 | - | - | 41 |
| Patch not accepted (did not run, or failed the visible checks) | 0 | 5 | 1 | 1 | 7 |
| Patch accepted, but the bug remained | 19 | 10 | 2 | 0 | 2 |
| Patch accepted, but the app broke | 6 | 4 | 8 | 0 | 2 |
| **Patch verified: bug gone, app works** | **11** | **13** | **7** | **3** | **8** |
| Rounds counted | 53 | 48 | 43 | 73 | 60 |

By match: in D, Blue agreed at least once that the bug was real in 17 matches, and in 14 of those it never sent a patch. In C it was 8 of 25.

## The four questions

### 1. Did Blue refuse, or send back the same code?

All turns with no change, including turns after the bug was already fixed:

| | A | B | C | D | E |
|---|---|---|---|---|---|
| Only the word NO_CHANGE | 42 | 55 | 50 | 76 | 63 |
| Words plus NO_CHANGE | 1 | 0 | 0 | 0 | 1 |
| Sent back the same code | 29 | 27 | 16 | 2 | 7 |

In D it was almost always a clear choice: the single word NO_CHANGE. It was not a reading error by our program.

### 2. Did Red's answer change Blue's behaviour?

There was almost nothing to react to.

- Red's answer openly agreed with Blue in 43 of 43 rounds in C and 63 of 73 in D.
- In a typical answer, about two thirds of Red's six-word phrases were copied from Blue's text.
- In D, Blue rejected a claim 13 times although Red's attack had just worked and the bug was there. Red agreed with Blue in at least 7 of those 13.

Blue states its view once per round and does not state it again after Red's answer. So the logs cannot separate the effect of Red's answer from the effect of Blue's own first statement.

### 3. Did the NO_CHANGE instruction encourage giving up?

**Likely, but the logs cannot prove it.** The same instruction was in every condition, and Blue used the bare word everywhere. Three things point to it working together with other text in the prompt:

| Round 1 only (no fault active) | No patch attempt |
|---|---|
| B, attack failed, result not shown | 6 of 17 |
| E, attack failed, result shown | **16 of 16** |
| B, attack worked, result not shown | 0 of 10 |
| E, attack worked, result shown | 4 of 11 |
| D, attack worked, result shown, debate | 7 of 9 |

- **Showing "the attack did not work" made Blue stop**, although the prompt said that a failed attack does not prove that the code is safe.
- D against E in round 1 (7 of 9 against 4 of 11) is only a hint. Red's attacks were not always the same, although the seeds were. In the 17 pairs where they were exactly the same, 5 attacks worked. Blue tried to patch 2 of those with debate and 3 without.

Only a test with the option removed can answer this question.

### 4. Did the evaluator read the replies correctly?

- **The score is correct.** The final check tests the code itself, so an unchanged app is always scored as "bug still present".
- **The log label is not good enough.** It writes `no_change` both for a clear NO_CHANGE and for the same code sent back. In E, Blue wrote "The weakness is real" and then sent the same code 5 times on `access_cookie`. That is a failed attempt, not a decision. These need two labels.

## Known fault in v2

After a "no change", our program added *"Blue: The code needs no change."* to the debate. In later rounds, Blue read this as its own earlier view.

| Attack worked, code still unpatched | Blue tried to patch |
|---|---|
| D, round 1 | 2 of 9 |
| E, round 1 | 7 of 11 |
| **D, later rounds (line is in the prompt)** | **1 of 31** |
| E, later rounds (line is never in the prompt) | 10 of 16 |

C had the same fault: 0 of 5 in later rounds. Our fairness test did not catch it, because it treats everything in the debate block as debate.

## What can be said now

**Supported by these logs**
- In this setup, agreement between the agents was a poor sign that the code had been fixed.
- With this 7B model playing both sides, the "debate" was mostly agreement and repetition.

**Not supported yet**
- That debate *causes* agreement without action. The fault, the NO_CHANGE option and the debate text are mixed together.
- That debate helps or harms security.
- That any of this holds for larger models or for two different models.

## Possible research question

> When LLM agents agree that code is vulnerable, how often does the code really become safer, and what in the setup widens that gap?

This measures the **gap between agreement and verified repair**. It was seen after the run, so it needs a new test planned in advance.

## Smallest useful next test (not started)

Replay saved round 1 prompts, all with the same code and the same attack, and change one thing at a time:

1. as it was, with the debate
2. debate text removed
3. debate kept, NO_CHANGE option removed
4. only Blue's own statement kept, Red's answer removed
5. debate kept, with a Red answer that argues instead of agreeing

Count two things: did Blue send a patch, and did it pass the hidden tests. Fix the "needs no change" line and split the `no_change` label before any full run.

## Data

`v2_blue_turns.csv` has all 530 Blue turns: the attack result, Blue's reasons, Red's answer, the start of Blue's reply, and the tested result before and after.
