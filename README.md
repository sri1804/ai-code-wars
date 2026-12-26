# AI Code Wars: Red Team vs Blue Team

**One AI attacks an app. Another AI owns the app and must defend it. Who should decide if the code needs a fix?**

<p align="center"><img src="docs/cover.png" width="520" alt="Four robots in a courtroom: an attacker AI, a defender AI, an AI judge and a Python helper. Scores out of 48: owner decides 6, AI judge decides 17, one AI with no fight 23."></p>

## The short version

- **Don't let an AI have the last word on its own bugs.** When the AI that owned the code could say no, only **6 of 48** games ended well. With an AI judge it was **17 of 48**.
- **The simple setup did well too.** One AI alone, with no fight, had the highest count: **23 of 48**. The gap to the judge is too small to be sure which is better.
- **"The attack failed" does not mean "the code is safe".** In an earlier test, one AI tried to fix a bug **71%** of the time when it could not see the attack results, and only **27%** when it could. The bug was there every time.

"Ended well" means the bug is gone **and** the app still works. Python tests check this, not an AI.

**Jump to:** [How it works](#how-it-works) · [Results](#the-main-result) · [A real game](#a-real-game) · [Part 1](#part-1-does-debate-help) · [Part 2](#part-2-who-should-decide-about-a-fix) · [Limits](#limits) · [Run it](#run-part-2-yourself)

## How it works

![How one round works: the attacker AI attacks, Python checks which attacks worked, the owner AI agrees or argues, then someone decides about the fix](docs/how_it_works.png)

## The main result

![Four ways to decide about a fix. Owner decides 6 of 48, AI judge decides 17 of 48, always fix 15 of 48, one AI with no fight 23 of 48](docs/four_setups.png)

The same numbers with their likely ranges are in [Part 2](#part-2-who-should-decide-about-a-fix).

## A real game

![The same shop app played two ways. When the owner decides, the app stays unsafe. When a judge decides, the owner adds a price check and the app ends up safe](docs/example_game.png)

Read both games in full: [owner decides](part2/results_full/transcripts/S3_qwen_order_desk_s2.md) and [judge decides](part2/results_full/transcripts/S4_qwen_order_desk_s2.md). This is one example. A forced fix does not always work.

## Where the idea came from

I started from the paper [RvB](https://arxiv.org/abs/2601.19726), where a red AI attacks code and a blue AI fixes it. I added a debate, an idea from [RedDebate](https://proceedings.mlr.press/v306/asad26a.html). This is my own small version, not a copy of either paper.

## Part 1: does debate help?

One AI model (Qwen2.5-Coder 7B) played both sides on 9 small apps, 135 games.

| | Fixed and working |
|---|---|
| Blue works alone | 13 of 27 |
| Red attacks, then Blue fixes | 10 of 27 |
| With debate | 9 of 27 |
| With debate, and the AIs see the test results | 7 of 27 |
| Without debate, and the AIs see the test results | 12 of 27 |

- **My planned question was the last two lines: does debate help? No clear answer.** The difference is -19 points, and the likely range is -44 to +7.
- In the logs I saw something else: when Blue could see the test results, it tried fewer fixes. So I wrote new rules first and ran one more test with 810 replies. **71% tried a fix with the results hidden, 27% with the results shown.** That is -44 points (-62 to -26), and it went down on all 9 apps.

<p align="center"><img src="docs/part1_result.png" width="560" alt="Share of replies that tried a fix: 71 percent with results hidden, 27 percent with results shown"></p>

More: [part1/README.md](part1/README.md)

## Part 2: who should decide about a fix?

Two different models, qwen2.5-coder 7B and granite4.1 8B. Each one owns an app, and the other one attacks it. They debate. The owner can defend with words and by changing the code. Then the attacker gets the new code and attacks again, up to 3 rounds.

There are 18 new apps with less common bug types from the OWASP Top 10:2025. 12 have a hidden bug, 6 have none. The AIs are not told which. In all, 288 games.

| Who decides about a fix | Safe and working, 12 apps with a bug | Still fine, 6 apps with no bug |
|---|---|---|
| The owner | 6 of 48 | 21 of 24 |
| **A judge** (a third model, gemma4) | **17 of 48** | 22 of 24 |
| Nobody: the owner must always send a fix | 15 of 48 | 17 of 24 |
| No fight: one AI checks its own code 3 times | 23 of 48 | 21 of 24 |

<p align="center"><img src="docs/part2_result.png" width="560" alt="Bar chart of the four setups with 95 percent ranges"></p>

| Comparison | Points | Likely range (95%) | What it means |
|---|---|---|---|
| **Judge minus owner (the main question)** | **+23** | **+7 to +39** | **The judge helped** |
| Judge minus "must always fix" | +4 | -14 to +22 | Not clear |
| Judge minus working alone | -12 | -35 to +10 | Not clear |

The rules were written and locked before the 18 apps were played: [part2/PROTOCOL.md](part2/PROTOCOL.md). Full tables: [part2/results_full/report.md](part2/results_full/report.md).

### Please read this before you use the numbers

- **I did not test whether a simple rule can do the same job as the AI judge.** The rule would be: "if an attack worked, you must fix it". It may be enough. When a real bug was there and an attack had worked, the judge said REAL 47 of 47 times. When every attack had failed, only 16 of 69 times. So a working attack was its strongest proof.
- **The attackers were weak.** Only 16% of their attacks on the apps with a bug worked (156 of 953).
- **Most of the gain came from one model.** As owner, qwen went from 0 to 10 of 24. granite went from 6 to 7 of 24.
- **"Working alone" is not a fair twin.** It got other instructions: "find any weakness and fix it". The owner in the fight was asked to decide if a weakness is real. So I cannot say that the fight itself hurts.
- **"Judge decides" is a package.** It is a second opinion, its reasons, a forced fix after REAL, and no fix after NOT REAL. I cannot say which part helped.

### Something both parts have in common

I looked at this after the run, so it is only a hint. In "the owner decides", when a bug was there but every attack had failed, qwen tried a fix 0 of 31 times. granite tried 22 of 37 times. So a failed attack may make some models relax, even when the bug is still there.

## What went wrong on the way

- **Part 1 needed three versions.** The first two had faults in my rules. All three are here: [part1](part1/README.md).
- **Part 2, one of the 6 practice apps gave away its own answers.** It is not part of the results: [part2/SCREEN_RULE.md](part2/SCREEN_RULE.md).
- **The model server crashed at the start of one game, in both sessions.** That game was started again and finished. All 288 games are counted.
- **My hidden attacks can miss something.** In one game ("must always fix", cookie_notes), an attack worked on a version that the hidden attacks called safe.

## Limits

These are small models on small apps that were made for this test. 12 apps are few, so only a big difference can show. Bigger models may behave in another way. "Safe" means that my attacks failed, not that the code is proven safe.

## What is in this folder

```
part1/                    Part 1: code, 9 apps, rules, every game
part2/                    Part 2: code, 18 apps, rules
  results_full/           all 288 games: every prompt, reply, attack, ruling, fix and score
  results_trial/          test games on old apps, used to choose the judge
  results_screen/         check that the new bugs are not too hard or too easy
  analysis/               works out the numbers again with separate code
docs/                     the pictures and charts
```

Check the Part 2 numbers yourself. You need only Python, no AI model:

```
cd part2
python analysis/check_part2.py
```

## Run Part 2 yourself

You need [Docker](https://docs.docker.com/get-started/), [Ollama](https://ollama.com/) and Python 3.10 or newer. In the `part2` folder:

```
ollama pull qwen2.5-coder:7b-instruct-q4_K_M
ollama pull granite4.1:8b
ollama pull gemma4:e4b
python war.py doctor
python war.py check
python war.py run --name try --cases order_desk
```

All games took about 5 hours on Kaggle (GPU T4 x2) with [this notebook](part2/notebooks/kaggle_part2.ipynb). Kaggle has no Docker, so the notebook uses a weaker sandbox. Do not use that mode on your own computer.

Use this only on the apps in this folder or on apps you own.

## Credits

The idea of two teams that each own an app, with a third model as judge, is mine. AI teams that attack and defend already exist ([example](https://arxiv.org/abs/2510.17521)), so I do not claim a new method. Three Part 1 apps come from OWASP PyGoat (MIT), see [THIRD_PARTY.md](part1/THIRD_PARTY.md).

License: [MIT](LICENSE)
