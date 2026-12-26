# Replay test

Written on 25 December 2026, after v3 and **before** the replay. It is the last run of this project. We publish it whatever it shows.

**Why:** in v2 and v3, Blue sent changed code far less often when the agents could see test results. We noticed this after the runs. In those matches Red saw the results too, so we could not say what caused it.

**Question:** if everything else in Blue's prompt stays the same, does showing the test results change how often Blue sends changed code?

**Prompts:** the 54 saved first Blue prompts of v3 conditions B and C (27 + 27). No agent had seen a result when they were made. The code is the original vulnerable app in all of them.

**Three arms:**
1. *original*: the saved prompt, unchanged.
2. *withheld*: a block after each attack says that the result is not available. Same structure and token count as in arm 3.
3. *shown*: the same block with the real result, in the same words as in conditions D and E.

5 fixed seeds per prompt, the same in all arms. 54 x 3 x 5 = 810 separate calls in random order. Same model, system prompt and settings as v3.

**Main measure:** the share of replies with *changed code* (complete, parses, differs from the source), **shown minus withheld**. Paired by prompt and seed, averaged per target over its B and C prompts, 95% t-interval over 9 targets.

**How we will read it:** all below 0 = showing results makes Blue send fewer fixes. All above 0 = more fixes. Includes 0 = no clear answer.

**Secondary, fixed now:** B and C separately; prompts where every attack failed; withheld minus original (the effect of an explicit "not available" block, not of length alone); shown minus original (a check that the odd "not available" text does not decide the answer).

**Not claimed:** nothing about whether the fixes are good, what the model "believes", or other models and apps.
