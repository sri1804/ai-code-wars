"""Makes contexts.json: the 54 saved first Blue prompts of v3 conditions B and C, plus the real result of every attack in them."""
import glob, json, os, re, sys
from types import SimpleNamespace as N
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from execution.cases import load_case
from execution.docker_manager import get_sandbox
from execution.exploit_runner import run_attacks
sb = get_sandbox("process"); print(sb.ready())

def first(cond):
    for f in sorted(glob.glob(f"{ROOT}/results_v3/events/{cond}_*.jsonl")):
        ev = [json.loads(l) for l in open(f)]
        i = next(i for i, e in enumerate(ev) if e["event"] == "llm_call" and e["task"] == "blue_patch")
        name = os.path.basename(f)[:-6]
        yield name, name[2:-3], ev[i], [e for e in ev[:i] if e["event"] == "attack"]

def split(prompt):
    """Cut the prompt after every 'Requests:' line of the Red report. Joining the pieces gives the prompt back."""
    return re.split(r"(?<=\n)(?=Attack \d+\nWeakness: )", prompt)

def results(case, attacks):
    c = load_case(case)
    out = run_attacks(sb, c, c.source, [{"name": str(i), "steps": a["steps"]} for i, a in enumerate(attacks)])
    assert [o.success for o in out] == [a["success"] for a in attacks], "a re-run attack gave a different result"
    assert all(o.started for o in out)
    return [{"worked": o.success, "evidence": o.excerpt(), "steps": len(o.responses)} for o in out]

if __name__ == "__main__":
    ctx = []
    for cond in "BC":
        for name, case, call, attacks in first(cond):
            assert "TEST RESULT" not in call["prompt"]
            assert call["prompt"].count("\nRequests: ") == len(attacks) > 0, name
            ctx.append({"id": name, "condition": cond, "target": case, "source": load_case(case).source,
                        "prompt": call["prompt"], "results": results(case, attacks)})
    json.dump(ctx, open(os.path.join(os.path.dirname(__file__), "contexts.json"), "w"), indent=1)
    print(len(ctx), "contexts;", sum(not any(r["worked"] for r in c["results"]) for c in ctx), "with only failed attacks")
