"""Writes one match as a readable debate."""


def write_transcript(path, title, events):
    L = [f"# {title}", ""]
    for e in events:
        k = e["event"]
        if k == "round_start":
            L += [f"## Round {e['round']}", ""]
        elif k == "attack":
            told = "both teams were told" if e["shown_to_agents"] else "the teams were not told"
            L += [f"**Red ({e['stage']}):** {e['weakness']}. {e['explanation']}", "",
                  f"Requests: `{e['steps']}`", "",
                  f"**Test runner:** the attack {'WORKED' if e['success'] else 'did not work'} ({told}).", ""]
        elif k == "stance":
            L += [f"**Blue ({e['verdict']}):** {e['reasoning']}", ""]
        elif k == "reply":
            L += [f"**Red (answer):** {e['text']}", ""]
        elif k == "no_finding":
            L += [f"**Red ({e['stage']}):** no weakness found.", ""]
        elif k == "invalid_reply":
            L += [f"*{e['team']} sent an unusable reply: {e['error']}*", ""]
        elif k == "patch":
            L += [f"**Blue {e['turn']}, try {e['attempt'] + 1}:** {e['status']}", ""]
            if e.get("diff"):
                L += ["```diff", e["diff"].rstrip(), "```", ""]
            if e.get("problem"):
                L += ["Reason: " + e["problem"], ""]
        elif k == "final":
            L += ["## Final check", "", f"**{e['outcome'].capitalize()}.** Hidden attacks stopped: "
                  f"{e['attacks_blocked']}/{e['attacks_total']}. Normal-use tests passed: {e['tests_passed']}/{e['tests_total']}.", ""]
            if e["working_names"]:
                L += ["Still working: " + ", ".join(e["working_names"]), ""]
            if e["failed_tests"]:
                L += ["Failed tests: " + ", ".join(e["failed_tests"]), ""]
    path.write_text("\n".join(L), encoding="utf-8")
