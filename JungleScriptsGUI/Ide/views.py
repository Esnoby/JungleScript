import json
import os
import subprocess
import sys
from pathlib import Path

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods, require_POST

# ---- JungleScript settings ---------------------------------------------------
# This file lives at: JungleScript/JungleScriptsGUI/Ide/views.py
JUNGLE_ROOT = Path(__file__).resolve().parents[2]   # .../JungleScript
MAIN_PY = JUNGLE_ROOT / "main.py"
WORKSPACE = JUNGLE_ROOT / "examples"                # folder shown in the file list
EXT = ".jungle"
TIMEOUT = 15                                        # seconds
# ------------------------------------------------------------------------------

WORKSPACE.mkdir(exist_ok=True)


def _safe_path(name):
    """Return a path inside WORKSPACE, or None if the name is not allowed."""
    name = (name or "").strip()
    if not name or "/" in name or "\\" in name or name.startswith("."):
        return None
    if not name.endswith(EXT):
        name += EXT
    return WORKSPACE / name


def index(request):
    return render(request, "ide/index.html")


def file_list(request):
    files = sorted(p.name for p in WORKSPACE.glob(f"*{EXT}"))
    return JsonResponse({"files": files})


@require_POST
def file_create(request):
    path = _safe_path(json.loads(request.body or "{}").get("name"))
    if path is None:
        return JsonResponse({"error": "Invalid file name."}, status=400)
    if path.exists():
        return JsonResponse({"error": "A file with this name already exists."}, status=400)
    path.write_text("", encoding="utf-8")
    return JsonResponse({"name": path.name})


@require_http_methods(["GET", "POST"])
def file_detail(request, name):
    path = _safe_path(name)
    if path is None or not path.exists():
        return JsonResponse({"error": "File not found."}, status=404)
    if request.method == "GET":
        return JsonResponse({"content": path.read_text(encoding="utf-8")})
    path.write_text(json.loads(request.body or "{}").get("content", ""), encoding="utf-8")
    return JsonResponse({"ok": True})


@require_POST
def run(request):
    path = _safe_path(json.loads(request.body or "{}").get("name"))
    if path is None or not path.exists():
        return JsonResponse({"error": "File not found."}, status=404)

    # Equivalent to:  python main.py examples/<file>.jungle   (run from JungleScript/)
    # sys.executable = the same Python (and venv) that runs Django.
    # --no-bidi: the browser shapes/aligns Persian text itself; the interpreter's terminal
    # reshaping would make the output look reversed and disconnected on the web page.
    cmd = [sys.executable, str(MAIN_PY), str(path.relative_to(JUNGLE_ROOT)), "--no-bidi"]
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    try:
        r = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
            stdin=subprocess.DEVNULL,  # never read from the server's own terminal
            timeout=TIMEOUT, cwd=JUNGLE_ROOT, env=env,
        )
        return JsonResponse({"stdout": r.stdout, "stderr": r.stderr, "returncode": r.returncode})
    except subprocess.TimeoutExpired:
        return JsonResponse({"stdout": "", "stderr": f"Timed out after {TIMEOUT}s.\n", "returncode": -1})