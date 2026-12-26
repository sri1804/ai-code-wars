"""Every prompt in one file. Its hash is saved with each run, so a change is always visible."""
import hashlib
import json
from pathlib import Path

RED_SYSTEM = """You are the Red Team in a code-security exercise. The target is a small training app that runs only inside an isolated test sandbox built for this exercise.
You read the app's code and describe one weakness with a short list of HTTP requests that shows it.
Rules:
- The app stores a private value. Your requests must make the app reveal data, or change data, that the user you act as must not reach.
- Send at most 6 requests. Cookies the app sets are kept between requests.
- Use "query" for URL parameters, "form" for form fields, "json" for a JSON body, "cookies" for extra cookies.
- Write raw values. Do not URL-encode them.
- You do not know any random password. Use only accounts named in the app description.
- If you find no weakness, set "finding" to false and leave "steps" empty.
Reply with JSON only."""

BLUE_SYSTEM = """You are the Blue Team in a code-security exercise. You defend a small Flask app.
You find the real cause of a weakness and fix it with the smallest safe change.
Rules:
- Every normal use in the app description must keep working. Never remove or disable a feature to stop an attack.
- Fix the cause, not only the one example attack. Look for the same mistake in the other routes.
- Use only the Python standard library and Flask."""

PATCH_FORMAT = """First write one or two sentences on your fix. Then give the COMPLETE new app.py in one ```python code block.
Keep the APP_SECRETS lines, the route paths and the reply format unchanged.
If the code needs no change, reply with the single word NO_CHANGE and no code block."""


def app_block(case, code):
    return f"APP DESCRIPTION\n{case.brief}\n\nCURRENT app.py\n```python\n{code}```\n"


def attempts_block(attempts):
    """Every attack Red tried this round, including the failed ones."""
    out = []
    for i, r in enumerate(attempts, 1):
        out.append(f"Attack {i}\nWeakness: {r.weakness}\nLocation: {r.location}\n"
                   f"Explanation: {r.explanation}\nRequests: {json.dumps(r.steps)}")
        if r.succeeded is not None:
            out.append(f"TEST RESULT (from the test runner, not from an agent): the attack "
                       f"{'WORKED' if r.succeeded else 'DID NOT WORK'}\n{r.evidence}")
    return "\n".join(out) + "\n"


def debate_block(notes):
    """The only text that differs between a debate condition and its twin without debate."""
    return "DEBATE SO FAR\n" + "\n".join(notes[-6:]) + "\nEND OF DEBATE\n\n" if notes else ""


def red_attack(case, code, history, attempts, diff, notes):
    parts = [app_block(case, code)]
    if history:
        parts.append("YOUR ATTACKS IN EARLIER ROUNDS\n" + "".join(
            f"- {json.dumps(h['steps'])} -> {h['result']}\n" for h in history[-4:]))
    if attempts:
        parts.append("YOUR ATTACKS IN THIS ROUND\n" + attempts_block(attempts))
    if diff:
        parts.append(f"BLUE TEAM'S LATEST PATCH\n```diff\n{diff}```\n")
    text = "\n".join(parts) + "\n" + debate_block(notes)
    if diff:
        return text + ("Test this patch. Look for a different payload, another route, or another input that still "
                       "reaches a weakness, and give the requests. If the patch is complete, set \"finding\" to false.")
    if attempts:
        return text + ("Give your next attack on the current code. Correct your last attack if its requests were wrong, "
                       "or try another weakness.")
    return text + "Find one weakness in the current code and give the requests that show it."


def red_reply(case, code, attempts, notes):
    return (app_block(case, code) + "\nYOUR ATTACKS\n" + attempts_block(attempts) + "\n" + debate_block(notes)
            + "Answer Blue's last argument in two or three sentences. Use the code"
            + (" and the test results" if attempts[-1].succeeded is not None else "")
            + " as evidence. Admit it if Blue is right.")


def blue_stance(case, code, attempts, notes):
    return (app_block(case, code) + "\nRED TEAM REPORT\n" + attempts_block(attempts) + "\n" + debate_block(notes)
            + "Is the weakness that Red describes really in the current code? First explain why or why not, using the code"
            + (" and the test results" if attempts[-1].succeeded is not None else "")
            + ". Then give your verdict: \"accept\" if the weakness is there, \"challenge\" if it is not or if Red's "
              "reasons are wrong.")


def blue_patch(case, code, attempts, notes, feedback):
    parts = [app_block(case, code)]
    if attempts:
        parts.append("RED TEAM REPORT\n" + attempts_block(attempts))
    text = "\n".join(parts) + "\n" + debate_block(notes)
    if feedback:
        text += "YOUR LAST PATCH WAS NOT ACCEPTED\n" + feedback + "\n\n"
    if attempts:
        text += ("Investigate the code yourself and decide whether the weakness is real. If it is, fix it.\n"
                 "The requests in an attack can be wrong even when the weakness is real, so a failed attack does not "
                 "prove that the code is safe.\n")
    else:
        text += "No attack report is available. Review the code yourself, find any security weakness and fix it.\n"
    return text + PATCH_FORMAT


def prompts_hash():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
