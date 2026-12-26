# AI Code Wars, Part 2: the rules

25 December 2026. Agreed over three rounds each with ChatGPT and Gemini. **LOCKED on 25 December 2026 at 22:06 IST**, after the trial on the old apps and before any model played one of the 18 apps.

## The question
When the owner of an app may refuse to fix a bug, does an AI judge lead to more apps that end up safe **and** working?

Part 1 showed why this matters: the AI often agreed that a bug was real and still sent no fix.

## Who plays
- **Team 1:** qwen2.5-coder 7B (Alibaba). **Team 2:** granite4.1 8B (IBM). They swap apps, so each model owns every app.
- **Judge:** gemma4 e4b (Google), chosen in the trial.
- **Trial gate:** each team model must give usable attacks and complete code at least 80% of the time on the old apps. If no two different models pass, we stop and ask Srikaavya.

## The apps
18 new small Flask apps in 6 less common types of the OWASP Top 10:2025. Each type has 2 apps with a planted bug and 1 with no planted bug. The old 9 are for practice only.

| OWASP type | Planted bug | No planted bug |
|---|---|---|
| A02 Security Misconfiguration | photo_wall, club_admin | server_card |
| A04 Cryptographic Failures | cookie_notes, member_pass | signed_diary |
| A06 Insecure Design | coin_shop, class_vote | snack_bar |
| A07 Authentication Failures | password_reset, staff_door | lab_door |
| A08 Software or Data Integrity Failures | order_desk, profile_backup | theme_backup |
| A10 Mishandling of Exceptional Conditions | code_safe, money_change | parcel_box |

Left out on purpose: A01 and A05 were in Part 1. A03 (supply chain) and A09 (logging) cannot be shown with web requests to one small app.

## One game
Each app is one game. The other team attacks it and its owner defends it. Two games are shown side by side as one match, but nothing passes between them. So this is "both attack each other", not a linked war, and we say so.

**Defending means two things:** with words (the owner answers in the debate) and with action (the owner changes the code).

Up to 3 rounds:
1. The attacker makes up to 3 attacks. Python runs them.
2. Debate: the attacker claims, the owner answers, the attacker replies once.
3. In setup 4 the judge reads the code, the claims, the test results and the debate. **REAL** means that at least one named claim is a real weakness in the current code.
4. The owner fixes or not, depending on the setup.
5. **The updated app goes to the other team.** In the next round the attacker gets the new code, sees what was changed, and attacks that version. If nothing was changed, it attacks the same version again.

After the last round Python scores the final version with hidden attacks and hidden normal-use tests. The judge never gives the score.

## Setups
| | Attack + debate | Who decides about a fix |
|---|---|---|
| S1 Alone | no | the owner, no attacker |
| S3 War + debate | yes | the owner |
| S4 War + debate + judge | yes | the judge |
| S5 War + debate + always fix | yes | nobody, a fix is always required |

"War without debate" (S2) is cut to save GPU time, so **Part 2 does not test debate**.

## Fixed rules
- REAL: no change is refused, up to 3 tries. If all fail, the code stays as it was.
- NOT REAL: no fix in that round. Wrong NOT REAL rulings count against the judge, and we report them.
- No usable claim: no debate, no ruling, no forced fix. The owner decides alone.
- Judge's reply unreadable after one retry: no ruling, the owner decides. We count it, and the game stays in S4. No game is removed.
- The owner sees the same reports, results and debate in S3, S4 and S5. S4 adds only the ruling, S5 only "you must send a fix".
- The same patch checks in all setups.
- The judge never sees the hidden attacks and tests.

## How we read it
- **Main:** S4 minus S3 on the 12 buggy apps, share safe and working. Paired by app, owner model and seed. One number per app (average over both owner models and 2 seeds), 95% t-interval over 12 apps. All above 0 = the judge helped. Includes 0 = no clear answer.
- **What S4 minus S3 means:** the whole "judge decides" package: a second opinion from another model, its written reasons, a forced fix after REAL and no fix after NOT REAL. It does not show which of these parts did the work. (Both reviewers asked for this note.)
- **Is the judge better than a simple rule?** S4 minus S5.
- **Did it beat one model alone?** S4 minus S1.
- **Harm:** apps with no planted bug that still work at the end, shown separately.
- Descriptive only: judge accuracy, how often owners refuse, results per model, tokens.
- With 12 apps, only a big difference can show.

## Size
18 apps x 4 setups x 2 owner models x 2 seeds = 288 games. Rough guess 8 to 12 GPU hours, in two or more sessions. The first trial games took about 3 minutes each, so it can be more. A new session plays only the games that are not done yet. Four workers play different apps at the same time. For this, each model gets 8,192 tokens of room instead of 16,384 (longest prompt in 59 trial games: 3,777, plus at most 2,048 for the reply), and Ollama answers two requests per model at once. We do not stop early because of the results.

## Steps
1. Build the 18 apps, each with a known good, weak and broken fix, and check them with Python.
2. Build the new game and its tests.
3. Trial matches on the old apps, about 1 GPU hour. Choose the judge, apply the gate, read the transcripts.
4. ChatGPT and Gemini check the final code and rules. Then lock them.
5. Full run. We publish whatever it shows.
6. Check the numbers again with separate code.
7. One GitHub page and one LinkedIn post for Part 1 and Part 2.

## Choosing the judge (written before the trial ended)
Both candidates answer the same judge questions from the trial. For each, take the share of REAL when a bug was there and the share of NOT REAL when none was there, and average the two. An unreadable reply counts as wrong. The higher average wins. If they are within 5 points, gemma4:e4b stays, because the trial games were played with it.

Result: when a bug was there, both said REAL 24 of 34 times. When none was there, gemma4 said NOT REAL 67 of 69 times and llama3.1 33 of 69 (1 unreadable). gemma4:e4b is the judge.

## Trial result
35 games on the old apps. Usable replies: 98% to 100% for both teams and the judge, so the gate is passed.

## Difficulty check
See SCREEN_RULE.md. Its 6 apps are never part of the results.

## Not claimed as new
AI teams that attack and defend already exist (arXiv 2510.17521), and so do AI debate and AI judges.

## Where the reviewers disagreed
Gemini wanted to keep S2 instead of S1, and did not want NOT REAL to block a fix. ChatGPT agreed with the choices above.
