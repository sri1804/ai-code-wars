"""AI Code Wars command line.

  python run_experiment.py doctor                      check Docker, Ollama and the model
  python run_experiment.py check                       prove that the referee is right
  python run_experiment.py run --name demo --backend scripted
  python run_experiment.py run --name pilot --seeds 3
  python run_experiment.py report --name pilot
"""
import argparse
import hashlib
import json
import sys
import time
from dataclasses import replace
from datetime import datetime, timezone

from agents.llm import LLMError, OllamaClient
from agents.scripted import ScriptedClient
from config import CONDITIONS, RESULTS, ROOT, Settings
from debate.debate_controller import Match
from debate.prompts import prompts_hash
from evaluation.security_metrics import crossfire, write_report
from evaluation.self_check import check_all
from evaluation.transcript import write_transcript
from execution.cases import all_case_ids, load_case, target_hash
from execution.docker_manager import SandboxError, get_sandbox


def code_sha256():
    """One hash over all Python files that can change a result."""
    h = hashlib.sha256()
    for f in sorted(p for d in ("agents", "debate", "execution", "evaluation") for p in (ROOT / d).glob("*.py")) + [ROOT / "config.py", ROOT / "run_experiment.py"]:
        h.update(f.name.encode() + f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def make_llm(backend, settings):
    return OllamaClient(settings) if backend == "ollama" else ScriptedClient(settings)


def need(label, ready):
    ok, msg = ready
    print(f"[{'ok' if ok else 'PROBLEM'}] {label}: {msg}")
    return ok


def cmd_doctor(a):
    s = need("sandbox", get_sandbox(a.sandbox).ready())
    m = need("model", make_llm(a.backend, settings_from(a)).ready())
    return 0 if s and m else 1


def cmd_check(a):
    sb = get_sandbox(a.sandbox)
    if not need("sandbox", sb.ready()):
        return 1
    bad = 0
    for case, problems in check_all(sb, a.cases).items():
        bad += bool(problems)
        print(f"  {'FAIL' if problems else 'ok  '} {case} {'; '.join(problems)}")
    print("The referee is right on every target." if not bad else f"{bad} target(s) cannot be trusted.")
    return 1 if bad else 0


def settings_from(a):
    s = Settings()
    given = {k: getattr(a, k) for k in ("model", "ollama_url", "max_rounds", "num_ctx", "temperature") if getattr(a, k, None) is not None}
    return replace(s, **given)


def read_jsonl(path):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass  # a half-written last line after a stopped session
    return out


def append(path, row):
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def cmd_run(a):
    settings = settings_from(a)
    llm, sandbox = make_llm(a.backend, settings), get_sandbox(a.sandbox)
    if not (need("sandbox", sandbox.ready()) and need("model", llm.ready())):
        return 1
    folder = RESULTS / a.name
    for sub in ("events", "transcripts"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
    fixed = {"backend": a.backend, "sandbox": sandbox.name, "model": llm.info, "settings": settings.as_dict(),
             "prompts_sha256": prompts_hash(), "code_sha256": code_sha256(), "targets_sha256": {c: target_hash(c) for c in all_case_ids()}}
    mf = folder / "manifest.json"
    if mf.exists():
        old = json.loads(mf.read_text(encoding="utf-8"))
        changed = [k for k in fixed if old.get(k) != fixed[k]]
        if changed:
            print(f"'{a.name}' was started with a different {', '.join(changed)}. Mixing them would spoil the results. Use a new --name.")
            return 1
    else:
        mf.write_text(json.dumps({**fixed, "started": datetime.now(timezone.utc).isoformat()}, indent=2), encoding="utf-8")

    runs_file = folder / "runs.jsonl"
    done = {(r["condition"], r["case"], r["seed"]) for r in read_jsonl(runs_file)}
    # Every condition is played on one target before moving on, so a stopped run is still balanced.
    todo = [(c, k, s) for s in range(a.first_seed, a.first_seed + a.seeds) for c in a.cases or all_case_ids() for k in a.conditions]
    for i, (cid, key, seed) in enumerate(todo, 1):
        if (key, cid, seed) in done:
            continue
        events, t0 = [], time.time()

        def log(event, **data):
            events.append({"event": event, "t": round(time.time() - t0, 2), **data})

        tag = f"{key}_{cid}_s{seed}"
        result = None
        try:
            result = Match(load_case(cid), CONDITIONS[key], seed, llm, sandbox, settings, log).play()
        except SandboxError as e:
            append(folder / "errors.jsonl", {"match": tag, "error": str(e)})
            print(f"[{i}/{len(todo)}] {tag}: NOT SCORED, sandbox error: {e}")
        except LLMError as e:
            print(f"{e}\nStopped at {tag}. Run the same command again to continue.")
            return 1
        finally:
            (folder / "events" / f"{tag}.jsonl").write_text(
                "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in events), encoding="utf-8")
        if result:
            write_transcript(folder / "transcripts" / f"{tag}.md", f"{cid}, {CONDITIONS[key].name}, seed {seed}", events)
            append(runs_file, {"condition": key, "case": cid, "seed": seed, "seconds": round(time.time() - t0, 1), **result})
            print(f"[{i}/{len(todo)}] {tag}: {result['outcome']} "
                  f"(attacks stopped {result['attacks_blocked']}/{result['attacks_total']}, "
                  f"tests {result['tests_passed']}/{result['tests_total']}, {time.time() - t0:.0f}s)", flush=True)
    return cmd_report(a)


def cmd_report(a):
    folder = RESULTS / a.name
    runs = read_jsonl(folder / "runs.jsonl")
    if not runs:
        print("No finished matches in", folder)
        return 1
    sandbox = get_sandbox(a.sandbox)
    if not need("sandbox", sandbox.ready()):
        return 1
    scored = {f"{r['condition']}_{r['case']}_s{r['seed']}" for r in runs}
    errors = len({e["match"] for e in read_jsonl(folder / "errors.jsonl")} - scored)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    path = write_report(folder, manifest, crossfire(sandbox, runs), errors)
    print("\n" + path.read_text(encoding="utf-8"))
    print("Saved in", folder)
    return 0


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("doctor", cmd_doctor), ("check", cmd_check), ("run", cmd_run), ("report", cmd_report)):
        c = sub.add_parser(name)
        c.set_defaults(fn=fn)
        c.add_argument("--sandbox", choices=["docker", "process"], default="docker")
        if name in ("doctor", "run"):
            c.add_argument("--backend", choices=["ollama", "scripted"], default="ollama")
            c.add_argument("--model")
            c.add_argument("--ollama-url")
        if name in ("run", "report"):
            c.add_argument("--name", required=True)
        if name in ("run", "check"):
            c.add_argument("--cases", nargs="+", choices=all_case_ids(), metavar="TARGET")
        if name == "run":
            c.add_argument("--conditions", nargs="+", choices=list(CONDITIONS), default=list(CONDITIONS))
            c.add_argument("--seeds", type=int, default=1)
            c.add_argument("--first-seed", type=int, default=1)
            c.add_argument("--max-rounds", type=int)
            c.add_argument("--num-ctx", type=int)
            c.add_argument("--temperature", type=float)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
