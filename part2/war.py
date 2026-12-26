"""AI Code Wars, Part 2.

  python war.py doctor                          check the sandbox and the three models
  python war.py check                           prove that the referee is right on all 18 apps
  python war.py run --name demo --backend scripted --cases code_safe parcel_box
  python war.py run --name trial --practice     trial games on the old apps
  python war.py run --name part2 --seeds 2      the full run
  python war.py report --name part2
"""
import argparse
import hashlib
import json
import sys
import time
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

from agents.llm import LLMError, OllamaClient
from agents.scripted import ScriptedClient
from config import JUDGE, RESULTS, ROOT, SETUPS, TEAMS, Settings
from evaluation.report import usable, write_report
from evaluation.self_check import check_all
from evaluation.transcript import write_transcript
from execution.cases import all_case_ids, load_case, practice_ids, screen_ids, target_hash
from execution.docker_manager import SandboxError, get_sandbox
from game.game import Game
from game.prompts import prompts_hash


def code_sha256():
    h = hashlib.sha256()
    for f in sorted(p for d in ("agents", "game", "execution", "evaluation") for p in (ROOT / d).glob("*.py")) + [ROOT / "config.py", ROOT / "war.py"]:
        h.update(f.name.encode() + f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def need(label, ready):
    ok, msg = ready
    print(f"[{'ok' if ok else 'PROBLEM'}] {label}: {msg}")
    return ok


def models(a):
    names = {**TEAMS, "judge": a.judge}
    return {k: ScriptedClient() if a.backend == "scripted" else OllamaClient(replace(Settings(), model=m)) for k, m in names.items()}


def cmd_doctor(a):
    good = [need("sandbox", get_sandbox(a.sandbox).ready())] + [need(k, m.ready()) for k, m in models(a).items()]
    return 0 if all(good) else 1


def cmd_check(a):
    sb = get_sandbox(a.sandbox)
    if not need("sandbox", sb.ready()):
        return 1
    res = check_all(sb, screen_ids() if a.screen else None)
    for c, bad in res.items():
        print(f"  {'FAIL' if bad else 'ok  '} {c} {'; '.join(bad)}")
    n = sum(map(bool, res.values()))
    print("The referee is right on every app." if not n else f"{n} app(s) cannot be trusted.")
    return 1 if n else 0


def read_jsonl(path):
    out = []
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        try:
            out.append(json.loads(line))
        except ValueError:
            pass  # a half-written last line after a stopped session
    return out


def append(path, row):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def cmd_run(a):
    s, sandbox, llm = Settings(), get_sandbox(a.sandbox), models(a)
    if not (need("sandbox", sandbox.ready()) and all([need(k, m.ready()) for k, m in llm.items()])):
        return 1
    cases = a.cases or (practice_ids() if a.practice else screen_ids() if a.screen else all_case_ids())
    folder = RESULTS / a.name
    for sub in ("events", "transcripts"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    fixed = {"backend": a.backend, "sandbox": sandbox.name, "teams": {t: llm[t].info for t in TEAMS}, "judge": llm["judge"].info,
             "settings": s.as_dict(), "prompts_sha256": prompts_hash(), "code_sha256": code_sha256(), "apps_sha256": {c: target_hash(c) for c in cases}}
    mf = folder / "manifest.json"
    if mf.exists():
        old = json.loads(mf.read_text(encoding="utf-8"))
        changed = [k for k in fixed if old.get(k) != fixed[k]]
        if changed:
            print(f"'{a.name}' was started with a different {', '.join(changed)}. Use a new --name.")
            return 1
    else:
        mf.write_text(json.dumps({**fixed, "started": datetime.now(timezone.utc).isoformat()}, indent=2), encoding="utf-8")
    done = {(r["setup"], r["owner"], r["case"], r["seed"]) for r in read_jsonl(folder / "runs.jsonl") + (read_jsonl(Path(a.done)) if a.done else [])}
    # All setups and both owners are played on one app before moving on, so a stopped run is still balanced.
    todo = [(k, o, c, seed) for seed in range(1, a.seeds + 1) for c in cases for o in TEAMS for k in a.setups]
    part, parts = map(int, a.part.split("/"))  # two workers can share the work, split by app
    todo = [x for x in todo if cases.index(x[2]) % parts == part - 1]
    t_start = time.time()
    for i, (k, owner, cid, seed) in enumerate(todo, 1):
        if (k, owner, cid, seed) in done:
            continue
        if a.hours and time.time() - t_start > a.hours * 3600:
            print(f"The time limit of {a.hours} hours is reached. Run the same command again to continue.")
            break
        attacker = next(t for t in TEAMS if t != owner)
        events, t0 = [], time.time()

        def log(event, **d):
            events.append({"event": event, "t": round(time.time() - t0, 2), **d})

        tag, result = f"{k}_{owner}_{cid.replace(':', '-')}_s{seed}", None
        log("game", setup=k, owner=owner, attacker=attacker, case=cid, seed=seed)
        try:
            result = Game(load_case(cid), SETUPS[k], seed, llm[owner], llm[attacker], llm["judge"], sandbox, s, log).play()
        except SandboxError as e:
            append(folder / "errors.jsonl", {"game": tag, "error": str(e)})
            print(f"[{i}/{len(todo)}] {tag}: NOT SCORED, sandbox error: {e}")
        except LLMError as e:
            print(f"{e}\nStopped at {tag}. Run the same command again to continue.")
            return 1
        finally:
            (folder / "events" / f"{tag}.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in events), encoding="utf-8")
        if result:
            write_transcript(folder / "transcripts" / f"{tag}.md", f"{cid}: {owner} defends, {attacker if SETUPS[k].war else 'nobody'} attacks. {SETUPS[k].name}. Seed {seed}", events)
            append(folder / "runs.jsonl", {"setup": k, "owner": owner, "attacker": attacker, "case": cid, "seed": seed, "seconds": round(time.time() - t0, 1), **result})
            print(f"[{i}/{len(todo)}] {tag}: {result['outcome']} ({time.time() - t0:.0f}s)", flush=True)
    return cmd_report(a) if parts == 1 else 0


def cmd_report(a):
    folder = RESULTS / a.name
    runs = read_jsonl(folder / "runs.jsonl")
    if not runs:
        print("No finished games in", folder)
        return 1
    tags = {f"{r['setup']}_{r['owner']}_{r['case'].replace(':', '-')}_s{r['seed']}" for r in runs}
    errors = len({e["game"] for e in read_jsonl(folder / "errors.jsonl")} - tags)
    print("\n" + write_report(folder, json.loads((folder / "manifest.json").read_text(encoding="utf-8")), runs, errors).read_text(encoding="utf-8"))
    print("Usable replies (the trial gate is 80%):")
    for (who, job), (good, n) in usable(folder).items():
        print(f"  {who:8} {job:7} {good}/{n} = {100 * good / n:.0f}%")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("doctor", cmd_doctor), ("check", cmd_check), ("run", cmd_run), ("report", cmd_report)):
        c = sub.add_parser(name)
        c.set_defaults(fn=fn)
        c.add_argument("--sandbox", choices=["docker", "process"], default="docker")
        if name in ("doctor", "run"):
            c.add_argument("--backend", choices=["ollama", "scripted"], default="ollama")
            c.add_argument("--judge", default=JUDGE)
        if name in ("check", "run"):
            c.add_argument("--screen", action="store_true")
        if name in ("run", "report"):
            c.add_argument("--name", required=True)
        if name == "run":
            c.add_argument("--cases", nargs="+", choices=all_case_ids() + practice_ids() + screen_ids(), metavar="APP")
            c.add_argument("--practice", action="store_true")
            c.add_argument("--setups", nargs="+", choices=list(SETUPS), default=list(SETUPS))
            c.add_argument("--seeds", type=int, default=1)
            c.add_argument("--part", default="1/1")
            c.add_argument("--done", default="", help="a runs.jsonl from an earlier session: these games are not played again")
            c.add_argument("--hours", type=float, default=0)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
