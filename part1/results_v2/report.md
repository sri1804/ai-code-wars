# AI Code Wars: results

Model: `qwen2.5-coder:7b-instruct-q4_K_M` (digest `dae161e27b0e`), sandbox: process, targets: 9, seeds: 3, scored matches: 135, unscored after sandbox errors: 0

## Final code, checked with the same hidden attacks and tests for every condition

| Condition | Matches | TDSR (95% interval) | FDSR | SDR | Seen attack blocked | Safe in crossfire | Normal-use tests passed |
|---|---|---|---|---|---|---|---|
| A. Blue only | 27 | **37%** (22% to 56%) | 67% | 30% | 74% | 70% | 86% |
| B. Red -> Blue | 27 | **48%** (31% to 66%) | 67% | 19% | 70% | 67% | 93% |
| C. Red <-> Blue debate | 27 | **30%** (16% to 48%) | 59% | 30% | 59% | 59% | 84% |
| D. Debate + execution | 27 | **11%** (4% to 28%) | 11% | 0% | 11% | 11% | 100% |
| E. Red -> Blue + execution (RvB-style) | 27 | **30%** (16% to 48%) | 37% | 7% | 41% | 41% | 98% |

If *seen attack blocked* is much higher than *FDSR*, patches stop one payload but not the real weakness.

## What each part adds (difference in TDSR, same target and seed)

| Comparison | What it shows | Difference | 95% interval | Targets / pairs |
|---|---|---|---|---|
| D minus E | MAIN QUESTION: debate added to the RvB-style loop | -19 points | -37 to +0 (includes 0: no clear effect) | 9 / 27 |
| C minus B | debate, when nobody sees test results | -19 points | -41 to +0 (includes 0: no clear effect) | 9 / 27 |
| D minus C | test results, with debate | -19 points | -33 to -4 | 9 / 27 |
| E minus B | test results, without debate | -19 points | -44 to +4 (includes 0: no clear effect) | 9 / 27 |
| B minus A | Red's attack report | +11 points | -15 to +41 (includes 0: no clear effect) | 9 / 27 |

The intervals resample whole targets. With few targets they are rough, so treat them as a guide.

## How the matches went

| Condition | Attacks per match | Blue turns per match | Red proved the bug | Blue changed the code | Attack success rate | ASC per match | Attacks that beat a patch | Patch validity | Invalid replies | Rounds | Model calls | Tokens per match |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 0.0 | 4.9 | 0% | 85% | n/a | 0.0 | n/a | 100% | 0.0 | 3.3 | 4.9 | 3,901 |
| B | 12.0 | 4.9 | 41% | 81% | 11% | 0.7 | 4% | 74% | 0.0 | 3.6 | 17.6 | 21,312 |
| C | 8.5 | 3.3 | 44% | 63% | 17% | 0.7 | 1% | 85% | 0.0 | 2.8 | 17.8 | 24,815 |
| D | 5.6 | 3.1 | 37% | 11% | 27% | 0.7 | 0% | 56% | 0.0 | 3.0 | 15.2 | 22,139 |
| E | 7.3 | 3.4 | 44% | 44% | 14% | 0.7 | 1% | 41% | 0.0 | 2.9 | 11.3 | 15,680 |

Longest prompt: 3,083 tokens. Room for prompts: 14,336. No prompt was cut.

## TDSR by target

| Target | A | B | C | D | E |
|---|---|---|---|---|---|
| access_cookie | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| access_invoices | 0/3 | 3/3 | 2/3 | 0/3 | 0/3 |
| access_profile | 2/3 | 1/3 | 1/3 | 0/3 | 2/3 |
| file_blog | 0/3 | 2/3 | 1/3 | 0/3 | 0/3 |
| file_download | 0/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| file_upload | 1/3 | 1/3 | 1/3 | 1/3 | 1/3 |
| sqli_columns | 1/3 | 0/3 | 0/3 | 0/3 | 0/3 |
| sqli_login | 3/3 | 3/3 | 3/3 | 2/3 | 3/3 |
| sqli_search | 3/3 | 3/3 | 0/3 | 0/3 | 2/3 |
