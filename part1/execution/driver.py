"""Runs INSIDE the sandbox. Standard library only.

Reads one JSON job on stdin, starts a fresh copy of the target app for each scenario,
sends the listed HTTP requests to it over loopback, and prints the raw responses.
It makes no security decision: the host judges the responses.
"""
import ctypes
import http.client
import json
import os
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

BODY_CAP = 65536
SERVE = (
    "import sys; sys.path.insert(0, '.')\n"
    "from app import app\n"
    "app.run('127.0.0.1', int(sys.argv[1]), debug=False, threaded=True)\n"
)


def isolate():
    """Process sandbox only: no network except loopback, and no root rights."""
    done = []
    if not hasattr(os, "geteuid") or os.geteuid() != 0:
        return done
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.unshare(0x40000000) == 0:  # CLONE_NEWNET
        import fcntl
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            fcntl.ioctl(s, 0x8914, struct.pack("16sh", b"lo", 0x1 | 0x40))  # bring lo up
        done.append("no-network")
    os.setgroups([])
    os.setgid(65534)
    os.setuid(65534)
    done.append("unprivileged-user")
    return done


def limits():
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    resource.setrlimit(resource.RLIMIT_FSIZE, (10 << 20, 10 << 20))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def send(port, step, jar):
    path = urllib.parse.quote(step.get("path", "/"), safe="/%?&=:;,@!$'()*+~.-_[]")
    if step.get("query"):
        path += ("&" if "?" in path else "?") + urllib.parse.urlencode(step["query"])
    headers = dict(step.get("headers") or {})
    body = None
    if step.get("json") is not None:
        body = json.dumps(step["json"]).encode()
        headers["Content-Type"] = "application/json"
    elif step.get("form") is not None:
        body = urllib.parse.urlencode(step["form"]).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    jar.update(step.get("cookies") or {})
    if jar:
        headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in jar.items())
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        conn.request(step.get("method", "GET"), path, body=body, headers=headers)
        r = conn.getresponse()
        text = r.read(BODY_CAP).decode("utf-8", "replace")
        for k, v in r.getheaders():
            if k.lower() == "set-cookie":
                name, _, value = v.split(";", 1)[0].partition("=")
                jar[name.strip()] = value.strip()
        return {"status": r.status, "body": text}
    except Exception as e:  # a crash or time-out is a result, not a driver error
        return {"status": 0, "body": "", "error": f"{type(e).__name__}: {e}"}
    finally:
        conn.close()


def run_scenario(files, sc, use_limits):
    work = tempfile.mkdtemp(prefix="aicw_")
    err_path = work + ".err"
    proc = None
    try:
        for rel, content in files.items():
            dest = os.path.join(work, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "w", encoding="utf-8") as f:
                f.write(content)
        port = free_port()
        env = {
            "PATH": os.environ.get("PATH", ""),
            "APP_SECRETS": json.dumps(sc["secrets"]),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        with open(err_path, "w") as err:
            proc = subprocess.Popen(
                [sys.executable, "-c", SERVE, str(port)], cwd=work, env=env,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=err,
                start_new_session=True, preexec_fn=limits if use_limits else None,
            )
        started, deadline = False, time.time() + 15
        while time.time() < deadline and proc.poll() is None:
            try:
                socket.create_connection(("127.0.0.1", port), 0.2).close()
                started = True
                break
            except OSError:
                time.sleep(0.03)
        responses = []
        if started:
            jar = {}
            for step in sc["steps"]:
                if step.get("op") == "tamper_cookies":
                    # Generic forgery: flip any plain-text role the app stored in a cookie.
                    for k, v in list(jar.items()):
                        jar[k] = step["map"].get(v.strip('"'), v)
                    continue
                responses.append(send(port, step, jar))
        with open(err_path, errors="replace") as f:
            tail = f.read()[-1500:]
        return {"id": sc["id"], "started": started, "responses": responses, "stderr": tail}
    finally:
        if proc and proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
        shutil.rmtree(work, ignore_errors=True)
        if os.path.exists(err_path):
            os.unlink(err_path)


def main():
    job = json.load(sys.stdin)
    isolation = isolate() if job.get("isolate") else ["container"]
    with ThreadPoolExecutor(max_workers=2) as pool:  # each scenario has its own app and folder
        out = list(pool.map(lambda sc: run_scenario(job["files"], sc, bool(job.get("isolate"))), job["scenarios"]))
    json.dump({"isolation": isolation, "results": out}, sys.stdout)


if __name__ == "__main__":
    main()
