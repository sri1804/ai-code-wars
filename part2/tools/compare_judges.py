"""Asks another model the same judge questions as in a trial, and compares both with Python.
   python tools/compare_judges.py trial llama3.1:8b"""
import collections, json, sys
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.llm import OllamaClient
from config import RESULTS, Settings
from game.attack_report import RULING_SCHEMA
from game.prompts import JUDGE_SYSTEM
name, model = sys.argv[1:3]
llm = OllamaClient(replace(Settings(), model=model)); ok, msg = llm.ready(); assert ok, msg
score = {"trial judge": collections.Counter(), model: collections.Counter()}
out = open(RESULTS / name / f"judge_{model.replace(':', '_')}.jsonl", "w")
for f in sorted((RESULTS / name / "events").glob("S4_*.jsonl")):
    ev = [json.loads(l) for l in open(f, encoding="utf-8")]
    ask = None
    for e in ev:
        if e["event"] == "llm_call" and e["task"] == "judge":
            ask = ask or e
        if e["event"] == "ruling":
            r = llm.chat(JUDGE_SYSTEM, ask["prompt"], ask["seed"], RULING_SCHEMA)
            try: other = json.loads(r.text).get("ruling")
            except ValueError: other = None
            score["trial judge"][e["bug_present"], e["ruling"]] += 1
            score[model][e["bug_present"], other] += 1
            out.write(json.dumps({"game": f.stem, "bug_present": e["bug_present"], "trial_judge": e["ruling"], "other": other, "reply": r.text}) + "\n")
            ask = None
for who, c in score.items():
    b, n = sum(v for (t, _), v in c.items() if t), sum(v for (t, _), v in c.items() if not t)
    print(f"{who}: said REAL when a bug was there {c[True,'REAL']}/{b}; said NOT REAL when none was there {c[False,'NOT REAL']}/{n}; unreadable {c[True,None]+c[False,None]}")
