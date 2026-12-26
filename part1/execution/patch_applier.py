"""Turns Blue's reply into a candidate file, or explains why it cannot be used."""
import ast
import difflib
import re

MAX_BYTES = 40_000


class PatchError(ValueError):
    pass


REFUSED = "no_change"      # Blue wrote NO_CHANGE and sent no code
SAME_CODE = "same_code"    # Blue sent a complete file that is the same as the current one


def extract_patch(reply, current):
    """Returns (new source, None), or (None, REFUSED), or (None, SAME_CODE). Raises PatchError if unusable."""
    blocks = re.findall(r"```(?:python|py)?[ \t]*\r?\n(.*?)```", reply, re.S | re.I)
    if not blocks:
        if "NO_CHANGE" in reply:
            return None, REFUSED
        raise PatchError("No ```python code block found. Send the complete app.py in one block.")
    code = max(blocks, key=len).replace("\r\n", "\n").strip() + "\n"
    if len(code.encode()) > MAX_BYTES:
        raise PatchError("The file is too large.")
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError) as e:
        raise PatchError(f"The code does not parse: {e}") from e
    names = {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    if "app" not in names:
        raise PatchError("The block is not the complete app.py: the line `app = Flask(...)` is missing.")
    if code.strip() == current.strip():
        return None, SAME_CODE
    return code, None


def diff(old, new):
    return "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), "before/app.py", "after/app.py"))
