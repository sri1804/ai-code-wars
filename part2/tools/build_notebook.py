"""Packs the project into a Kaggle notebook.  python tools/build_notebook.py trial|screen|full OUT.ipynb [HOURS] [DONE.jsonl]"""
import base64, io, json, sys, textwrap, zipfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; kind, out = sys.argv[1:3]
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(R.rglob("*")):
        rel = f.relative_to(R)
        if f.is_file() and rel.parts[0] != "results" and "__pycache__" not in rel.parts and ".pytest_cache" not in rel.parts and f.suffix != ".ipynb":
            z.write(f, f"war/{rel}")
    if len(sys.argv) > 4:  # games of earlier sessions, names only: they are not played again
        rows = [json.loads(l) for l in open(sys.argv[4], encoding="utf-8")]
        z.writestr("war/done.jsonl", "".join(json.dumps({k: r[k] for k in ("setup", "owner", "case", "seed")}) + "\n" for r in rows))
b = "\n".join(textwrap.wrap(base64.b64encode(buf.getvalue()).decode(), 120))
def cell(t, s): return {"cell_type": t, "metadata": {}, "source": s.splitlines(True), **({"outputs": [], "execution_count": None} if t == "code" else {})}
two = """import json
def start(args, i, n):
    return subprocess.Popen(['python', '-u', 'war.py', 'run', *args.split(), '--sandbox', 'process', '--part', f'{i}/{n}'], stdout=open(f'/tmp/w{i}.log', 'a'), stderr=subprocess.STDOUT)
def workers(args, n):
    t0, ps, seen, crashed = time.time(), [], [0] * n, {}
    for i in range(1, n + 1):
        ps.append(start(args, i, n))
        time.sleep(20)
    while True:
        over = True
        for i in range(n):
            code = ps[i].poll()
            text = open(f'/tmp/w{i+1}.log').read()
            new = text[seen[i]:]
            if new.strip(): print(f'worker {i+1}:', new, flush=True)
            seen[i] = len(text)
            if code is None:
                over = False
            elif code and 'Stopped at ' in text:
                # The model server failed. Same game once more; after a second failure it is left out, listed and reported.
                tag = text.rsplit('Stopped at ', 1)[1].split('. Run')[0]
                crashed[tag] = crashed.get(tag, 0) + 1
                print('SERVER FAILED at', tag, 'time', crashed[tag], '\\n', open('/tmp/ollama.log').read()[-2500:], flush=True)
                if crashed[tag] > 3: continue
                if crashed[tag] == 2:
                    k, owner, rest = tag.split('_', 2)
                    row = json.dumps({'setup': k, 'owner': owner, 'case': rest.rsplit('_s', 1)[0], 'seed': int(rest.rsplit('_s', 1)[1])}) + '\\n'
                    open('done.jsonl', 'a').write(row); open('results/left_out.jsonl', 'a').write(row)
                time.sleep(30)
                ps[i] = start(args, i + 1, n)
                over = False
        if over: break
        time.sleep(30)
    print('crashes:', crashed or 'none')
"""
run = {"trial": ["!python war.py run --name trial --practice --setups S4 --sandbox process --hours 1.5\nassert _exit_code == 0",
                 "!ollama stop gemma4:e4b\n!ollama pull llama3.1:8b > /dev/null 2>&1\n!python tools/compare_judges.py trial llama3.1:8b"],
       "screen": [two + "workers('--name screen --screen --setups S3 S5 --hours 1.5', 2)", "!python war.py report --name screen"],
       "full": [two + "workers('--name part2 --seeds 2 --hours " + (sys.argv[3] if len(sys.argv) > 3 else "11") + (" --done done.jsonl" if len(sys.argv) > 4 else "") + "', 4)", "!python war.py report --name part2"]}[kind]
cells = [cell("markdown", f"# AI Code Wars, Part 2: {kind} run\n\nKaggle has no Docker, so this uses the weaker process sandbox. Do not run it on your own computer."),
 cell("code", f'import base64, io, os, shutil, zipfile\nPROJECT = """{b}"""\nzipfile.ZipFile(io.BytesIO(base64.b64decode(PROJECT))).extractall("/kaggle/working")\nos.chdir("/kaggle/working/war")\nprint(sorted(os.listdir()))'),
 cell("code", "!nvidia-smi -L\n!pip install -q flask==3.0.3 werkzeug==3.0.6\n!apt-get update -qq\n!apt-get install -y -q zstd > /dev/null\n!curl -fsSL https://ollama.com/install.sh | sh"),
 cell("code", "import subprocess, time, urllib.request\nenv = {**os.environ, 'OLLAMA_MAX_LOADED_MODELS': '3', 'OLLAMA_NUM_PARALLEL': '" + ("2" if kind == "full" else "1") + "', 'OLLAMA_KEEP_ALIVE': '3h'}\nserver = subprocess.Popen(['ollama', 'serve'], stdout=open('/tmp/ollama.log', 'w'), stderr=subprocess.STDOUT, env=env)\nfor _ in range(30):\n    try:\n        print(urllib.request.urlopen('http://127.0.0.1:11434/api/version').read()); break\n    except OSError:\n        time.sleep(1)"),
 cell("code", "for m in ('qwen2.5-coder:7b-instruct-q4_K_M', 'granite4.1:8b', 'gemma4:e4b'):\n    r = subprocess.run(['ollama', 'pull', m], capture_output=True, text=True)\n    print(m, 'ok' if r.returncode == 0 else r.stderr[-300:])"),
 cell("code", "!python war.py doctor --sandbox process\nassert _exit_code == 0, 'Setup problem, see above'"),
 cell("code", "!python war.py check --sandbox process" + (" --screen" if kind == "screen" else "") + "\nassert _exit_code == 0, 'An app failed its check'"),
 *[cell("code", c) for c in run], cell("code", "!ollama ps\nshutil.make_archive('/kaggle/working/war_results', 'zip', 'results')")]
json.dump({"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}}, "nbformat": 4, "nbformat_minor": 4}, open(out, "w"), indent=1)
