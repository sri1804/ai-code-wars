"""Loads a target. Agents may only ever be given `source` and `brief`."""
import hashlib
import json
import secrets as pysecrets
from dataclasses import dataclass
from pathlib import Path

from config import PRACTICE, SCREEN, TARGETS


@dataclass
class Case:
    id: str
    category: str
    origin: str
    brief: str
    source: str
    files: dict
    secret_names: list
    oracle: dict
    seen: dict
    held_out: list
    public_tests: list
    hidden_tests: list
    scripted_bypass: str
    planted: bool = True   # is there a bug that we put in? Never shown to any agent.
    folder: str = ""

    @property
    def sha256(self):
        return code_hash(self.source)

    def fixture(self, name):
        """Known-good / weak / broken patches. For validation and scripted mode only."""
        return (Path(self.folder) / "fixtures" / f"{name}.py").read_text(encoding="utf-8")

    def new_secrets(self):
        """Fresh random values for every scenario, so a secret cannot be guessed or reused."""
        return {n: f"{n}-{pysecrets.token_hex(8)}" for n in self.secret_names}


def code_hash(code):
    return hashlib.sha256(code.encode()).hexdigest()


def folder_of(case_id):
    """'name' is a study app. 'practice:name' is an old app, 'practice:name@fixed' its known good version."""
    kind, _, name = case_id.rpartition(":")
    base = {"practice": PRACTICE, "screen": SCREEN, "": TARGETS}[kind]
    return base / name.split("@")[0]


def load_case(case_id):
    folder = folder_of(case_id)
    d = json.loads((folder / "case.json").read_text(encoding="utf-8"))
    fixed = case_id.endswith("@fixed")
    return Case(
        id=case_id, category=d["category"], origin=d["origin"], brief=d["brief"],
        source=(folder / ("fixtures/reference.py" if fixed else "app.py")).read_text(encoding="utf-8"),
        files=d.get("files", {}), secret_names=d["secrets"], oracle=d["oracle"],
        seen=d["exploits"]["seen"], held_out=d["exploits"]["held_out"],
        public_tests=d["tests"]["public"], hidden_tests=d["tests"]["hidden"],
        scripted_bypass=d["scripted_bypass"], planted=d.get("planted_bug", True) and not fixed, folder=str(folder),
    )


def all_case_ids():
    return sorted(p.parent.name for p in TARGETS.glob("*/case.json"))


def practice_ids():
    names = sorted(p.parent.name for p in PRACTICE.glob("*/case.json"))
    return [c for n in names for c in (f"practice:{n}", f"practice:{n}@fixed")]


def screen_ids():
    return sorted("screen:" + p.parent.name for p in SCREEN.glob("*/case.json"))


def target_hash(case_id):
    """Covers the app AND its attacks and tests, so changed scoring is noticed too."""
    f = folder_of(case_id)
    return hashlib.sha256((f / "app.py").read_bytes() + (f / "case.json").read_bytes()).hexdigest()
