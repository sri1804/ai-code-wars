# Protocol v3

Written on 24 December 2026, **before** the v3 run. The pilot (v1, `pilot_v1/`) and v2 (`results_v2_analysis/`) are reported separately and never merged with v3.

## What changed from v2

1. **Fault removed.** In v2, after a "no change" our program wrote "Blue: The code needs no change." into the debate, and Blue mostly repeated it in later rounds. Nothing is written into the debate now. A test checks this.
2. **Two labels instead of one:** Blue said NO_CHANGE, or Blue sent the same code back.
3. **Stricter interval:** a t-interval over targets. The old bootstrap gave false alarms in about 10% of simulated studies with 9 targets.
4. **Blue also has a turn when Red gives no usable report,** as long as the code is still the original. After an accepted patch, "Red finds nothing" ends the round. In v2 this happened in only 2 rounds of D and none of E.
5. **New seeds (4, 5, 6),** so v3 is not a repeat of v2's random choices.
6. **A fix counts only if the app started in every final check.** An attack that never ran is not a blocked attack. If the app starts in some checks but not in others, all checks are run once more. This never happened in v2 (0 of 135).

Everything else is the same.

## Question

Does an explicit debate make the patches better, when everything else is the same?

**Main measure:** the difference in TDSR between D and E (bug blocked by all hidden attacks AND all normal-use tests pass), paired by target and seed, with a 95% t-interval over targets (one number per target). All other comparisons are secondary.

**How we will read it:** if the interval is all above 0, debate helped. If it is all below 0, debate hurt. If it includes 0, the run gives no clear answer, and we will say exactly that.

## One round, the same in B, C, D and E

1. Red attacks, up to 3 attempts. In D and E it sees the result after each one and stops early if one works. In B and C nobody sees results, so it always uses all 3.
2. **Only in C and D:** Blue argues whether the weakness is real, and Red answers. Words only.
3. Blue gets the source, Red's explanations, all attempts and, in D and E, all results. It decides whether to patch. **A failed attack does not block Blue.**
4. If the code changed, Red sees the patch and attacks it once.
5. If Red gives a usable attack on the patch, Blue gets one chance to revise.

A (Blue only) has steps 3 and 5 without Red.

## What is equal in D and E

| Control | Rule |
|---|---|
| Red's attack budget | 3 attempts per round, plus 1 on the patch |
| Execution feedback | The same results, in the same words |
| Blue's patch turns | 1 per round, plus at most 1 revision (only after a usable attack on the patch), up to 3 corrections each |
| Acceptance of a patch | The app starts, the public tests pass, attacks that worked are blocked |
| Final attacks and tests | The same hidden set |
| Stopping | 5 rounds, or 2 rounds in a row with no code change and no attack that worked |
| Memory window | 16,384 tokens, so a longer debate prompt is not cut. The report warns if one comes too close |
| Random seeds | Set by round and step, so shared steps have the same seed |

`tests/test_fairness.py` checks this: with the debate text cut out, D and E send the same prompts, with the same seeds, in the same order.

**What cannot be equal:** debate makes two more model calls per round and its prompts are longer. The report shows calls and tokens. Once the teams' replies differ, a match can also run for more or fewer rounds. The limits stay the same, but the number used can differ, so the report shows attacks and Blue turns per match.

## Second result: agreement without repair

In C and D we count the rounds in which Blue accepts Red's claim, and in how many of them the code stays unchanged. After the run, every version of the code is tested again, so that only rounds where the bug is really there are counted. This is a description, not a test.

## Known limits

- **v3 is a corrected, exploratory rerun.** It uses the same 9 targets that shaped the rules.
- **A win for D would not prove that arguing is the cause.** D also makes two more model calls per round. That would need a version of E with two extra calls and no debate.
- 9 targets in 3 categories, one small model. Only a large effect can show.
- In the pilot, `access_cookie` and `file_download` were never fixed and `sqli_login` was always fixed. They are kept, so that the benchmark does not change in the middle. Medium-difficulty targets come in a later, separate experiment.
- The rules were changed after seeing the pilot, on the same 9 targets. A later run on new targets would be stronger evidence.
- On Kaggle the patched apps are not cut off from the network.
