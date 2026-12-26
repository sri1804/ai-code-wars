# Difficulty check, written before it was run (25 December 2026)
Why: the 18 study apps use new OWASP types. If small models fix almost none or almost all, the judge cannot change anything.
What: 6 extra apps (folder screen/), one per type, never used in the study. S3 and S5 only, both owners, 1 seed, 24 games. S4 is never played here.
ChatGPT's point: read S3 and S5 apart, never as one total, and never use their difference. Gemini's point: 24 games are few, so this is a soft check, not a target to tune to.
Rule:
- Go on with the 18 apps UNCHANGED if S5 leaves at least 3 of 12 apps safe and working, and S3 at most 10 of 12.
- Otherwise do not start the full run. Show Srikaavya the result first. Any change happens once, before the 18 apps are frozen, and is written down.

## Result (25 December 2026)
S5: 8 of 12 safe and working. S3: 7 of 12. Both inside the rule, so the 18 apps stay unchanged.
One of the 6 apps, road_quiz, had a mistake: its description gives the right answers, so honest use counted as a working attack. Without it: S5 8 of 10, S3 7 of 10, still inside the rule. We checked the 18 study apps for the same mistake: in none of them can a visitor see the secret by normal use.
