"""Works out the Part 2 numbers again from the raw game logs, without using the scoring code.
Run from the part2 folder: python analysis/check_part2.py"""
import json, statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T = 2.200985  # t value for 12 apps, 95%
score, judge, reply = {}, {}, {}
for f in sorted((ROOT / "results_full" / "events").glob("*.jsonl")):
    ev = [json.loads(line) for line in open(f, encoding="utf-8")]
    g, end = ev[0], [e for e in ev if e["event"] == "final"][0]
    planted = json.loads((ROOT / "targets" / g["case"] / "case.json").read_text(encoding="utf-8"))["planted_bug"]
    score[g["setup"], g["owner"], g["case"], g["seed"], planted] = end["started"] and not end["working_names"] and not end["failed_tests"]
    bug, worked, first = None, False, True
    for e in ev:
        if e["event"] == "round_start":
            bug, worked, first = e["bug_present"], False, True
        elif e["event"] == "attack":
            worked = worked or e["success"]
        elif e["event"] == "ruling":
            k = ("bug, an attack worked" if worked else "bug, every attack failed") if bug else "no known bug"
            a = judge.setdefault(k, [0, 0]); a[0] += e["ruling"] == "REAL"; a[1] += 1
        elif e["event"] == "patch" and first:
            first = False
            if g["setup"] == "S3" and bug and not worked:
                a = reply.setdefault(g["owner"], [0, 0]); a[0] += e["status"] in ("accepted", "rejected"); a[1] += 1
print(len(score), "games")
for s, name in (("S1", "Alone"), ("S3", "Owner decides"), ("S4", "Judge decides"), ("S5", "Always fix")):
    v = [x for k, x in score.items() if k[0] == s and k[4]]
    print(f"{name}: {sum(v)} of {len(v)} safe and working")
apps = sorted({k[2] for k in score if k[4]})
for a, b in (("S4", "S3"), ("S4", "S5"), ("S4", "S1"), ("S3", "S1")):
    d = [100 * st.mean(score[a, o, c, s, True] - score[b, o, c, s, True] for o in ("qwen", "granite") for s in (1, 2)) for c in apps]
    m, h = st.mean(d), T * st.stdev(d) / len(d) ** .5
    print(f"{a} minus {b}: {m:+.0f} points ({m-h:+.0f} to {m+h:+.0f})")
print("Judge said REAL:", {k: f"{a} of {b}" for k, (a, b) in judge.items()})
print("Owner decides, bug there, every attack failed, a fix was tried:", {k: f"{a} of {b}" for k, (a, b) in reply.items()})
