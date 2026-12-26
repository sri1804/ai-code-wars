"""Two ways to run a target app. Both take the same job and return the same result."""
import hashlib
import json
import os
import shutil
import subprocess
import sys

from config import ROOT


class SandboxError(RuntimeError):
    """The sandbox itself failed. This is never counted as an attack or patch result."""


def _call(cmd, job, timeout, env=None):
    try:
        p = subprocess.run(cmd, input=json.dumps(job), capture_output=True, text=True,
                           encoding="utf-8", timeout=timeout, env=env)
    except subprocess.TimeoutExpired as e:
        raise SandboxError(f"sandbox timed out after {timeout}s") from e
    if p.returncode != 0:
        raise SandboxError(f"sandbox exited with {p.returncode}: {p.stderr[-800:]}")
    return json.loads(p.stdout)


class DockerSandbox:
    """Default. Every job gets a new container with no network and no host files."""
    name = "docker"

    def __init__(self):
        h = hashlib.sha256()
        for f in ("docker/Dockerfile", "execution/driver.py"):
            h.update((ROOT / f).read_bytes())
        self.image = f"aicw-target:{h.hexdigest()[:12]}"

    def ready(self, build=True):
        if not shutil.which("docker"):
            return False, "Docker is not installed (install Docker Desktop and start it)."
        if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
            return False, "Docker is installed but not running. Start Docker Desktop."
        if subprocess.run(["docker", "image", "inspect", self.image], capture_output=True).returncode == 0:
            return True, f"image {self.image}"
        if not build:
            return False, f"image {self.image} is not built yet"
        p = subprocess.run(["docker", "build", "-t", self.image, "-f", "docker/Dockerfile", "."],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode != 0:
            return False, "docker build failed:\n" + p.stderr[-1500:]
        return True, f"image {self.image} (just built)"

    def run(self, files, scenarios):
        cmd = ["docker", "run", "--rm", "-i", "--network", "none", "--read-only",
               "--tmpfs", "/tmp:rw,size=64m,mode=1777", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges", "--memory", "384m", "--cpus", "1",
               "--pids-limit", "64", self.image]
        return _call(cmd, {"files": files, "scenarios": scenarios}, 60 + 25 * len(scenarios))


class ProcessSandbox:
    """For throw-away Linux machines such as Kaggle, where Docker is not available.

    Weaker than Docker: the app can still read world-readable files on the machine.
    Do not use it on a computer you care about.
    """
    name = "process"

    def ready(self, build=True):
        if os.name != "posix":
            return False, "The process sandbox is Linux only. Use Docker on Windows."
        try:
            out = self.run({"app.py": "from flask import Flask\napp = Flask(__name__)\n"},
                           [{"id": "ping", "secrets": {}, "steps": [{"path": "/"}]}])
        except SandboxError as e:
            return False, str(e)
        if not out["results"][0]["started"]:
            return False, "test app did not start: " + out["results"][0]["stderr"]
        got = out["isolation"]
        note = "isolation: " + (", ".join(got) or "none")
        if "no-network" not in got:
            note += " | WARNING: patched apps can reach the network here"
        return True, note

    def run(self, files, scenarios):
        env = {"PATH": os.environ.get("PATH", "")}
        return _call([sys.executable, str(ROOT / "execution" / "driver.py")],
                     {"files": files, "scenarios": scenarios, "isolate": True},
                     60 + 25 * len(scenarios), env)


def get_sandbox(name):
    return {"docker": DockerSandbox, "process": ProcessSandbox}[name]()
