"""Loads a target. Agents may only ever be given `source` and `brief`."""
import hashlib
import json
import secrets as pysecrets
from dataclasses import dataclass

from config import TARGETS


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

    @property
    def sha256(self):
        return code_hash(self.source)

    def fixture(self, name):
        """Known-good / weak / broken patches. For validation and scripted mode only."""
        return (TARGETS / self.id / "fixtures" / f"{name}.py").read_text(encoding="utf-8")

    def new_secrets(self):
        """Fresh random values for every scenario, so a secret cannot be guessed or reused."""
        return {n: f"{n}-{pysecrets.token_hex(8)}" for n in self.secret_names}


def code_hash(code):
    return hashlib.sha256(code.encode()).hexdigest()


def load_case(case_id):
    d = json.loads((TARGETS / case_id / "case.json").read_text(encoding="utf-8"))
    return Case(
        id=case_id, category=d["category"], origin=d["origin"], brief=d["brief"],
        source=(TARGETS / case_id / "app.py").read_text(encoding="utf-8"),
        files=d.get("files", {}), secret_names=d["secrets"], oracle=d["oracle"],
        seen=d["exploits"]["seen"], held_out=d["exploits"]["held_out"],
        public_tests=d["tests"]["public"], hidden_tests=d["tests"]["hidden"],
        scripted_bypass=d["scripted_bypass"],
    )


def all_case_ids():
    return sorted(p.parent.name for p in TARGETS.glob("*/case.json"))


def target_hash(case_id):
    """Covers the app AND its attacks and tests, so changed scoring is noticed too."""
    folder = TARGETS / case_id
    return hashlib.sha256((folder / "app.py").read_bytes() + (folder / "case.json").read_bytes()).hexdigest()
