"""Draws docs/replay_result.png from results_replay/calls.jsonl. Needs matplotlib."""
import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = [json.loads(l) for l in open(f"{R}/results_replay/calls.jsonl")]
ctx = json.load(open(f"{R}/replay/contexts.json"))
failed = {c["id"] for c in ctx if not any(r["worked"] for r in c["results"])}
def share(arm, ids):
    x = [r["label"] == "changed_code" for r in rows if r["arm"] == arm and r["id"] in ids]
    return 100 * sum(x) / len(x), sum(x), len(x)
INK, SOFT, GREY, BLUE = "#191919", "#666666", "#b4b4b4", "#257de0"
plt.rcParams["font.family"] = ["Inter", "Liberation Sans", "DejaVu Sans"]
fig = plt.figure(figsize=(8, 8), dpi=150, facecolor="white")
fig.text(.07, .925, "Seeing test results made a small AI model\ntry far fewer security fixes", size=20, weight="bold", color=INK, va="center", linespacing=1.3)
fig.text(.07, .838, "Share of replies with changed code. The bug was there every time.", size=13, color=SOFT)
ax = fig.add_axes([.07, .175, .86, .62])
y = 0
for title, ids in (("All 54 prompts", {c["id"] for c in ctx}), ("The 32 prompts where every attack had failed", failed)):
    ax.text(0, y + .52, title, size=14, weight="bold", color=INK, va="center")
    for name, arm, col in (("Results marked \"not available\"", "withheld", GREY), ("Real test results shown", "shown", BLUE)):
        p, k, n = share(arm, ids)
        ax.text(0, y - .02, name, size=12.5, color=SOFT, va="center")
        ax.barh(y - .42, p, height=.42, color=col)
        ax.text(p + 1.2, y - .42, f"{int(p + .5)}%", size=19, weight="bold", color=INK, va="center")
        ax.text(p + 12, y - .42, f"{k} of {n}", size=12, color=SOFT, va="center")
        y -= 1.05
    y -= .75
ax.set_xlim(0, 100); ax.set_ylim(y + 1.15, .85); ax.axis("off")
fig.text(.07, .06, "One model (Qwen2.5-Coder 7B, 4-bit), 9 small Python apps, first turn only, 5 tries per prompt.\n"
         "Main result, all prompts: -44 points (95% interval -62 to -26, one number per app).\nTrying a fix is not the same as a correct fix.", size=11, color=SOFT, linespacing=1.5)
fig.savefig(f"{R}/docs/replay_result.png")
