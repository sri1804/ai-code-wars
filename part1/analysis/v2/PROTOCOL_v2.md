# Protocol v2

Written on 23 December 2026, **before** the v2 run. The pilot (v1) is in `pilot_v1/` and is reported separately.

## Question

Does an explicit debate make the patches better, when everything else is the same?

**Main measure:** the difference in TDSR between D and E (bug blocked by all hidden attacks AND all normal-use tests pass), paired by target and seed, with a 95% interval that resamples targets. All other comparisons are secondary.

**How we will read it:** if the interval is all above 0, debate helped. If it is all below 0, debate hurt. If it includes 0, the run gives no clear answer, and we will say exactly that.

## One round, the same in B, C, D and E

1. Red attacks, up to 3 attempts. In D and E it sees the result after each one and stops early if one works. In B and C nobody sees results, so it always uses all 3.
2. **Only in C and D:** Blue argues whether the weakness is real, and Red answers. Words only.
3. Blue gets the source, Red's explanations, all attempts and, in D and E, all results. It decides whether to patch. **A failed attack does not block Blue.**
4. If the code changed, Red sees the patch and attacks it once.
5. Blue gets one chance to revise.

A (Blue only) has steps 3 and 5 without Red.

## What is equal in D and E

| Control | Rule |
|---|---|
| Red's attack budget | 3 attempts per round, plus 1 on the patch |
| Execution feedback | The same results, in the same words |
| Blue's patch turns | 1 per round, plus 1 revision, up to 3 corrections each |
| Acceptance of a patch | The app starts, the public tests pass, attacks that worked are blocked |
| Final attacks and tests | The same hidden set |
| Stopping | 5 rounds, or 2 rounds in a row with no code change and no attack that worked |
| Memory window | 16,384 tokens, so a longer debate prompt is not cut. The report warns if one comes too close |
| Random seeds | Set by round and step, so shared steps have the same seed |

`tests/test_fairness.py` checks this: with the debate text cut out, D and E send the same prompts, with the same seeds, in the same order.

**What cannot be equal:** debate makes two more model calls per round and its prompts are longer. The report shows calls and tokens. Once the teams' replies differ, a match can also run for more or fewer rounds. The limits stay the same, but the number used can differ, so the report shows attacks and Blue turns per match.

## Known limits

- 9 targets in 3 categories, one small model. Only a large effect can show.
- In the pilot, `access_cookie` and `file_download` were never fixed and `sqli_login` was always fixed. They are kept, so that the benchmark does not change in the middle. Medium-difficulty targets come in a later, separate experiment.
- The rules were changed after seeing the pilot, on the same 9 targets. A later run on new targets would be stronger evidence.
- On Kaggle the patched apps are not cut off from the network.
