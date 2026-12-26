import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from execution.docker_manager import get_sandbox  # noqa: E402


@pytest.fixture(scope="session")
def sandbox():
    """Uses Docker unless AICW_SANDBOX=process is set."""
    sb = get_sandbox(os.environ.get("AICW_SANDBOX", "docker"))
    ok, msg = sb.ready()
    if not ok:
        pytest.skip(msg)
    return sb
