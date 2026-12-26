# AI Code Wars, Part 1: does debate help an AI fix bugs?

*This is Part 1. The [main page](../README.md) tells the whole story, with Part 2.*

The same small AI model plays two roles on 9 small Python web apps with a known security bug. **Red** attacks. **Blue** tries to fix the code. Python tests, not an AI judge, decide who is right.

This is a small **adaptation** of the red-blue idea in [RvB](https://arxiv.org/abs/2601.19726), with a debate step inspired by [RedDebate](https://proceedings.mlr.press/v306/asad26a.html). It is not a replication of either paper. See [PAPER_NOTES.md](PAPER_NOTES.md).

## Results in short

1. **My planned question: does debate help Blue fix more bugs? No clear answer.** In the planned comparison (D and E, where the agents see test results), 7 of 27 matches ended with a real fix with debate, and 12 of 27 without it. The difference is -19 points, and the 95% interval is -44 to +7.
2. **What I noticed after the run, without planning to look:** when Red and Blue could see the test results, Blue tried a fix on its first turn in only 5 (D) and 9 (E) of 27 matches. Without the results it was 21 (B) and 18 (C). The bug was there every time.
3. **So I ran one last test with the rules written first.** The same 54 saved prompts, with either the real test results or a block of the same length that says "not available". **Showing the results lowered the share of replies with a fix from 71% to 27%: -44 points, 95% interval -62 to -26. Blue tried fewer fixes on all 9 apps.**

"Tried a fix" means that Blue sent back complete code that parses and differs from the original. It does not mean that the fix was correct.

![Share of replies where the AI tried a fix](docs/replay_result.png)

Blue's prompt says in plain words that a failed attack does not prove that the code is safe. Even so, with the results shown it tried a fix in only 27% of replies, and in 9% when every attack had failed.

**What this does not show:** it is one small model (Qwen2.5-Coder 7B, 4-bit), 9 small apps and the first turn only. I also do not know why the model does it. In the full matches, showing results did not clearly change how many bugs were fixed. I do not claim that debate hurts, that test results are bad for security, or that bigger models do the same.

## The main run (v3): 135 matches

| | Red's report | Debate | Agents see test results | Fixed, app still works | Tokens per match |
|---|---|---|---|---|---|
| A. Blue only | no | no | no | 13 of 27 | 3,996 |
| B. Red → Blue | yes | no | no | 10 of 27 | 18,393 |
| C. Debate | yes | yes | no | 9 of 27 | 29,431 |
| D. Debate + results | yes | yes | yes | 7 of 27 | 30,896 |
| E. Red → Blue + results (closest to RvB) | yes | no | yes | 12 of 27 | 19,783 |

- **D minus E was the planned comparison.** They differ only in the debate, and `tests/test_fairness.py` checks that.
- **Blue alone had the most fixes, 13 of 27, and the team setups used about 4.6 to 7.7 times as many tokens.** I could not show that teams fix more. That does not prove they are worse or equal: E minus A is -4 points (-27 to +20).
- Debate adds two model calls per round. So D minus E measures debate *with* its extra calls, not the arguing alone.
- "Fixed" means that all hidden attacks fail and all normal-use tests pass.
- *Patch validity* in the full report is not comparable between conditions. In A, B and C a patch is accepted if the app starts. In D and E it must also pass the visible tests and block the attacks that worked.

Full tables: [results_v3/report.md](results_v3/report.md). Rules: [PROTOCOL.md](PROTOCOL.md).

## The last test: 810 calls

54 saved Blue prompts from B and C, where no agent had seen a result. Each was asked again in three versions, with 5 fixed seeds.

| What Blue saw after each attack | Tried a fix |
|---|---|
| Nothing (original prompt) | 183 of 270 (68%) |
| "Result not available" (same length as the real results) | 191 of 270 (71%) |
| The real test results | 72 of 270 (27%) |

| Comparison | Points | 95% interval |
|---|---|---|
| **Main: real results minus "not available"** | **-44** | **-62 to -26** |
| Prompts where every attack had failed: 116 of 160 down to 14 of 160 | -61 | -74 to -49 |
| "Not available" minus original | +3 | -6 to +12 |

**810 calls are not 810 independent results.** Each interval uses one number per app, so the sample size is 9 apps. For the prompts where every attack had failed it is 8 apps, because for `sqli_login` at least one attack always worked.

The model was `qwen2.5-coder:7b-instruct-q4_K_M`, digest `dae161e27b0e`. The exact files are hashed in [results_replay/manifest.json](results_replay/manifest.json).

The rules were written before the run: [replay/REPLAY_PROTOCOL.md](replay/REPLAY_PROTOCOL.md). What each outcome would mean was also written first: [replay/AGREED_BEFORE_RESULT.md](replay/AGREED_BEFORE_RESULT.md).

## All runs, including the ones with problems

| Run | D minus E | What happened |
|---|---|---|
| v1, pilot | -11 (-33 to +11) | Blue could patch only after a successful attack, so it often got no turn |
| v2 | -19 (-41 to +4) | My code put the line "The code needs no change" into the debate in later rounds |
| v3 | -19 (-44 to +7) | Faults fixed, new seeds, rules frozen before the run |

All three use the same 9 apps, and I changed the rules after v1 and v2. So they are not three independent studies, and I never add them together. Details: [pilot_v1](pilot_v1/README.md), [analysis/v2](analysis/v2/V2_TRANSCRIPT_ANALYSIS.md).

## One match

Each round has the same steps. The exact rules are in [PROTOCOL.md](PROTOCOL.md).

1. **Red** attacks with real HTTP requests, up to 3 attempts.
2. **The test runner** fires them at the app in a sandbox.
3. *Debate conditions only:* **Blue** argues whether the bug is real, and **Red** answers.
4. **Blue** gets Red's report on every attempt, also the failed ones, and decides whether to patch. Only in D and E does it also see the test results.
5. **Red** attacks the patch once. If that gives a usable attack, **Blue** may revise the patch.
6. The patched app goes into the next round, up to 5 rounds.
7. **The final check** runs hidden attacks and hidden normal-use tests that neither team has seen.

How an attack is judged: a new random secret is placed in the app each time. The attack worked only if that secret leaks, or if protected data was changed.

## The nine targets

| Type | From OWASP PyGoat | Written for this project |
|---|---|---|
| SQL injection | `sqli_login` | `sqli_search`, `sqli_columns` |
| Broken access control | `access_cookie` | `access_invoices`, `access_profile` |
| Insecure file handling | `file_blog` | `file_download`, `file_upload` |

Each one is checked with several attacks, so a patch that blocks one attack but leaves the weakness can still fail.

## Run it on Windows

Install [Docker Desktop](https://docs.docker.com/get-started/), [Ollama](https://ollama.com/) and Python 3.10 or newer. Start Docker Desktop. Then, in PowerShell, in this folder:

```
ollama pull qwen2.5-coder:7b-instruct-q4_K_M
python run_experiment.py doctor
python run_experiment.py check
python run_experiment.py run --name demo --backend scripted --cases sqli_login
python run_experiment.py run --name first --cases sqli_login
python run_experiment.py run --name v3 --seeds 3 --first-seed 4
```

- `doctor` builds the sandbox image and checks the model.
- `check` proves that the test runner judges every target correctly.
- `--backend scripted` uses fixed answers, so it needs no model. It tests the pipeline only. **Its scores are not results.**
- If a run stops, use the same command again. It continues where it stopped.

The program itself needs no Python packages. To run the tests: `pip install -r requirements.txt`, then `python -m pytest`.

## Run it on Kaggle

In Kaggle, make a new notebook, choose File > Import Notebook, and pick `notebooks/kaggle_v3.ipynb` (main run, about 3.5 hours) or `notebooks/kaggle_replay.ipynb` (last test, about 3 hours). The whole project is packed inside each one. Choose GPU T4 x2, then Save Version > Save & Run All. If you change the project code, the packed copy in the notebook does not change with it. Kaggle has no Docker, so it uses `--sandbox process`: an unprivileged user and limits on memory and time. It also tries to cut the network, but Kaggle did not allow that, so **in my runs the network was open**. This is much weaker than Docker. It is fine on a throw-away Kaggle machine, but do not use it on your own computer.

## What is in this repository

```
results_v2/  results_v3/   every prompt, reply, attack, patch and score
results_replay/            the 810 replies of the last test
analysis/                  scripts that work out the numbers again
config.py, run_experiment.py
agents/  debate/           Red, Blue, all prompts, the match rules
execution/  evaluation/    sandbox, attack runner, tests, scoring
targets/<name>/            app.py, attacks, tests, known good and bad patches
replay/                    the last test: rules, prompts, code
tests/                     71 tests
```

To check the numbers yourself:

```
python analysis/check_replay.py            # the last test, separate code
python analysis/retest_versions.py v3      # tests every code version again (Linux)
python analysis/first_turn.py              # Blue's first turn in v2 and v3
```

## Limits

- 9 small single-file apps, 3 bug types, one model on both teams. With 9 apps, smaller effects can easily be missed.
- The apps shaped the rules. New apps would be stronger evidence.
- The first-turn pattern in v2 and v3 was found after the runs. Only the last test had its rules fixed first.
- "Fixed" means that it stopped the attacks we tried. It is not a proof of security.

Use this only on the apps in this folder or on other apps you own.

## Credits

Three apps are adapted from OWASP PyGoat (MIT), see [THIRD_PARTY.md](THIRD_PARTY.md). All scores come from Python tests.
