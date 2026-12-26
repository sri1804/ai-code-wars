# Pilot (protocol v1), 22 December 2026

A separate, preliminary experiment. **Do not merge these numbers with v2.** The rules changed because of what the pilot showed.

Qwen2.5-Coder 7B Instruct Q4_K_M (digest dae161e27b0e), Kaggle, 9 targets x 5 conditions x 3 seeds = 135 matches, none unscored. The full logs are in Version 1 of the Kaggle notebook (`ai_code_wars_results.zip`). The old rules are in `code/`.

**Do not use the intervals in the two tables below.** They were made with older methods that are too narrow for 9 apps. With the method we use now, D minus E is -11 points (-33 to +11), so there is no clear answer.

| Condition | TDSR (95% interval) | FDSR | SDR | Seen attack blocked | Safe in crossfire | Normal-use tests passed |
|---|---|---|---|---|---|---|
| A. Blue only | 37% (22 to 56) | 74% | 37% | 74% | 74% | 83% |
| B. Red -> Blue | 56% (37 to 72) | 78% | 22% | 85% | 85% | 88% |
| C. Debate | 37% (22 to 56) | 63% | 26% | 67% | 63% | 91% |
| D. Debate + execution | 19% (8 to 37) | 30% | 11% | 37% | 33% | 97% |
| E. Red -> Blue + execution | 30% (16 to 48) | 37% | 7% | 37% | 37% | 99% |

| Comparison | Difference in TDSR | 95% interval |
|---|---|---|
| D minus E | -11 points | -30 to +7 |
| C minus B | -19 points | -33 to -4 |
| D minus C | -19 points | -41 to 0 |
| E minus B | -26 points | -48 to -7 |
| B minus A | +19 points | +7 to +30 |

## Why the rules changed

In D and E, Blue could patch only after an attack had worked. From the 135 transcripts:

| | A | B | C | D | E |
|---|---|---|---|---|---|
| Matches where Blue never had a patch turn | 0 | 0 | 0 | 11 | 15 |
| Matches with at least one accepted patch | 25 | 26 | 20 | 13 | 10 |
| Matches fixed | 10 | 15 | 10 | 5 | 8 |

So D and E measured how well Red writes attacks, not only how well Blue repairs. Debate also gave Red extra attacks and Blue extra patch turns, and in D Red withdrew its claim in 20 of 27 matches, which could end the round. These are faults of the v1 rules, so v1 cannot answer the main question.
