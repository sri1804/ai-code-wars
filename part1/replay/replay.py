"""Replay test: the same saved prompts, and only the test-result block changes. Rules: REPLAY_PROTOCOL.md"""
import collections, hashlib, json, math, os, random, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from agents.llm import OllamaClient
from config import Settings
from debate.prompts import BLUE_SYSTEM
from execution.patch_applier import PatchError, extract_patch

ARMS = ("original", "withheld", "shown")
SEEDS = (9101, 9102, 9103, 9104, 9105)
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306}
HEAD = "TEST RESULT (from the test runner, not from an agent): "


def insert(prompt, blocks):
    """Put one block after each 'Requests:' line, exactly where conditions D and E show the results."""
    it = iter(blocks)
    out = re.sub(r"(?m)^Requests: .*$", lambda m: m.group(0) + "\n" + next(it), prompt)
    assert next(it, None) is None
    return out


def shown(r):
    return f"{HEAD}the attack {'WORKED' if r['worked'] else 'DID NOT WORK'}\n{r['evidence']}"


def withheld(r, count):
    """Same structure and token count as the real block, but it only says that the result is not available."""
    want = count(shown(r)); n = max(1, r["steps"])
    def make(k):
        lines = [["not", "available"] for _ in range(n)]
        for i in range(k):
            lines[i % n].append(("not", "available")[i % (2 * n) // n])
        return f"{HEAD}not available\n" + "\n".join(f"step {i}: HTTP {' '.join(w)}\n" for i, w in enumerate(lines, 1))
    best, k = make(0), 0
    while count(make(k)) < want:
        k += 1; best = min(best, make(k), key=lambda t: abs(count(t) - want))
    return best


def build(ctx, count):
    for c in ctx:
        c["arms"] = {"original": c["prompt"], "withheld": insert(c["prompt"], [withheld(r, count) for r in c["results"]]),
                     "shown": insert(c["prompt"], [shown(r) for r in c["results"]])}


def label(reply, source):
    try:
        new, why = extract_patch(reply, source)
    except PatchError:
        return "unusable"
    return "changed_code" if new is not None else why


def interval(rows, a, b, keep=lambda r: True):
    """Paired by prompt and seed, one number per target, 95% t-interval over targets."""
    v = {(r["id"], r["seed"], r["arm"]): r["label"] == "changed_code" for r in rows if keep(r)}
    d = collections.defaultdict(lambda: collections.defaultdict(list))
    for (i, s, arm), x in v.items():
        if arm == a and (i, s, b) in v:
            d[i[2:-3]][i].append(int(x) - int(v[i, s, b]))
    m = {t: sum(sum(x) / len(x) for x in p.values()) / len(p) for t, p in d.items()}
    n, mu = len(m), sum(m.values()) / len(m)
    if n < 2:
        return mu, None, None, n
    h = T95[n - 1] * math.sqrt(sum((x - mu) ** 2 for x in m.values()) / (n - 1) / n)
    return mu, mu - h, mu + h, n


def report(rows, ctx):
    failed = {c["id"] for c in ctx if not any(r["worked"] for r in c["results"])}
    line = lambda name, a, b, k=lambda r: True: "| {} | {:+.0f} | {} | {} |".format(name, *(lambda m, lo, hi, n: (
        100 * m, "n/a" if lo is None else f"{100*lo:+.0f} to {100*hi:+.0f}", n))(*interval(rows, a, b, k)))
    L = ["# Replay test: results", "", "| Arm | Calls | Changed code | NO_CHANGE | Same code | Unusable |", "|---|---|---|---|---|---|"]
    for a in ARMS:
        k = collections.Counter(r["label"] for r in rows if r["arm"] == a)
        L.append(f"| {a} | {sum(k.values())} | {k['changed_code']} | {k['no_change']} | {k['same_code']} | {k['unusable']} |")
    L += ["", "| Comparison (points, changed code) | Difference | 95% interval | Targets |", "|---|---|---|---|",
          line("**MAIN: shown minus withheld**", "shown", "withheld"),
          line("B prompts only", "shown", "withheld", lambda r: r["id"][0] == "B"),
          line("C prompts only", "shown", "withheld", lambda r: r["id"][0] == "C"),
          line("Prompts where every attack failed", "shown", "withheld", lambda r: r["id"] in failed),
          line("Withheld minus original", "withheld", "original"),
          line("Shown minus original", "shown", "original"), "", "| Target | original | withheld | shown |", "|---|---|---|---|"]
    for t in sorted({c["target"] for c in ctx}):
        s = [[r["label"] == "changed_code" for r in rows if r["id"][2:-3] == t and r["arm"] == a] for a in ARMS]
        L.append(f"| {t} | " + " | ".join(f"{sum(x)}/{len(x)}" for x in s) + " |")
    L += ["", "| Prompts | Arm | Changed code |", "|---|---|---|"]
    for nm, ids in (("every attack failed", failed), ("at least one attack worked", {c["id"] for c in ctx} - failed)):
        for a in ARMS:
            x = [r["label"] == "changed_code" for r in rows if r["arm"] == a and r["id"] in ids]
            L.append(f"| {nm} ({len(ids)}) | {a} | {sum(x)}/{len(x)} |")
    return "\n".join(L) + "\n"


def main(out, count, client=None):
    os.makedirs(out, exist_ok=True)
    ctx = json.load(open(os.path.join(HERE, "contexts.json"))); build(ctx, count)
    client = client or OllamaClient(Settings()); ok, msg = client.ready(); assert ok, msg
    gap = [count(c["arms"]["withheld"]) - count(c["arms"]["shown"]) for c in ctx]
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest() for f in ("contexts.json", "replay.py", "REPLAY_PROTOCOL.md")}
    json.dump({"model": client.info, "settings": Settings().as_dict(), "seeds": SEEDS, "sha256": sha,
               "token_gap_withheld_minus_shown": {"min": min(gap), "max": max(gap)}}, open(f"{out}/manifest.json", "w"), indent=1)
    json.dump({c["id"]: c["arms"] for c in ctx}, open(f"{out}/prompts.json", "w"), indent=1)
    print("token gap withheld minus shown:", min(gap), "to", max(gap), flush=True)
    path = f"{out}/calls.jsonl"; rows = [json.loads(l) for l in open(path)] if os.path.exists(path) else []
    done = {(r["id"], r["seed"], r["arm"]) for r in rows}
    jobs = [(c, s, a) for c in ctx for s in SEEDS for a in ARMS]; random.Random(2026).shuffle(jobs)
    t0 = time.time()
    with open(path, "a") as f:
        for n, (c, s, a) in enumerate(jobs, 1):
            if (c["id"], s, a) in done:
                continue
            r = client.chat(BLUE_SYSTEM, c["arms"][a], s)
            row = {"id": c["id"], "seed": s, "arm": a, "label": label(r.text, c["source"]), "prompt_tokens": r.prompt_tokens,
                   "output_tokens": r.output_tokens, "seconds": r.seconds, "reply": r.text}
            rows.append(row); f.write(json.dumps(row) + "\n"); f.flush()
            if n % 30 == 0:
                print(n, "of", len(jobs), f"{time.time()-t0:.0f}s", flush=True)
    text = report(rows, ctx); open(f"{out}/report.md", "w").write(text); print(text)


if __name__ == "__main__":
    from tokenizers import Tokenizer
    for repo in ("Qwen/Qwen2.5-Coder-7B-Instruct", "Qwen/Qwen2.5-Coder-0.5B-Instruct", "Qwen/Qwen2.5-7B-Instruct"):  # one tokenizer
        try:
            tok = Tokenizer.from_pretrained(repo); break
        except Exception as e:
            print(repo, e)
    main(sys.argv[1], lambda t: len(tok.encode(t, add_special_tokens=False).ids))
