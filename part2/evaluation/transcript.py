"""Writes one game as a readable story."""


def write_transcript(path, title, events):
    L = [f"# {title}", ""]
    for e in events:
        k = e["event"]
        if k == "round_start":
            L += [f"## Round {e['round']}", "", f"*Python, not shown to anyone: a known bug is {'still there' if e['bug_present'] else 'not there'}, the app {'works' if e['works'] else 'is broken'}.*", ""]
        elif k == "attack":
            L += [f"**Attacker, try {e['attempt']}:** {e['weakness']}. {e['explanation']}", "", f"Requests: `{e['steps']}`", "",
                  f"**Test runner:** the attack {'WORKED' if e['success'] else 'did not work'}.", ""]
        elif k == "answer":
            L += [f"**Owner ({e['verdict']}):** {e['reasoning']}", ""]
        elif k == "reply":
            L += [f"**Attacker answers:** {e['text']}", ""]
        elif k == "ruling":
            L += [f"**JUDGE: {e['ruling'] or 'no readable ruling'}.** {e.get('reasoning', '')}", ""]
        elif k == "no_finding":
            L += ["**Attacker:** finds no weakness.", ""]
        elif k == "invalid_reply":
            L += [f"*The {e['team']} sent an unusable reply: {e['error']}*", ""]
        elif k == "patch":
            L += [f"**Owner changes the code, try {e['attempt'] + 1}:** {e['status']}", ""]
            L += ["```diff", e["diff"].rstrip(), "```", ""] if e.get("diff") else []
            L += ["Reason: " + e["problem"], ""] if e.get("problem") else []
        elif k == "final":
            L += ["## Final check by Python", "", f"**{e['outcome'].capitalize()}.** Hidden attacks stopped: {e['attacks_blocked']}/{e['attacks_total']}. Normal-use tests passed: {e['tests_passed']}/{e['tests_total']}.", ""]
    path.write_text("\n".join(L), encoding="utf-8")
