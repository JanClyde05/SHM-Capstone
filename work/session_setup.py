# Session set-up for the assistant's Python tool (scratch, not part of the project deliverables).
# exec(Path(r"D:\Antigravity\Projects\SHM-Capstone\work\session_setup.py").read_text(encoding="utf-8"))
import datetime
import hashlib
import html as html_module
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

repo = Path(r"D:\Antigravity\Projects\SHM-Capstone")
project_dir = repo / "PCB Files" / "Claude Build"
code_dir = repo / "Code Files" / "Claude Build"
firmware_dir = code_dir / "firmware" / "SHM_Claude"
app_dir = code_dir / "android_app"
main_dir = app_dir / "app" / "src" / "main"
www_dir = main_dir / "assets" / "www"
java_dir = main_dir / "java" / "com" / "shmcapstone" / "span"
simulator_dir = code_dir / "simulator"
work_dir = repo / "work" / "simulator-check"
phone_dir = repo / "work" / "phone"
phone_dir.mkdir(parents=True, exist_ok=True)
PYTHON = r"C:\Python314\python.exe"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
ADB = str(Path(os.environ["LOCALAPPDATA"]) / "Android" / "Sdk" / "platform-tools" / "adb.exe")
PACKAGE = "com.shmcapstone.span"

exec((repo / "work" / "session_helpers.py").read_text(encoding="utf-8"))


def write_lf(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    normalized = content.replace("\r\n", "\n")
    if not normalized.endswith("\n"):
        normalized += "\n"
    path.write_bytes(normalized.encode("utf-8"))


def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new)


def edit_file(path, edits):
    path = Path(path)
    source = path.read_text(encoding="utf-8")
    for label, old, new in edits:
        source = replace_once(source, old, new, label)
    write_lf(path, source)


def run(command, cwd=None, timeout=120, env=None):
    return subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
        encoding="utf-8",
        errors="replace",
    )


def adb(*arguments, timeout=60):
    return run([ADB, *arguments], timeout=timeout)


def adb_bytes(*arguments, timeout=60):
    completed = subprocess.run([ADB, *arguments], capture_output=True, timeout=timeout)
    return completed.stdout


def phone_shot(name, show=True, scale=0.33):
    raw = adb_bytes("exec-out", "screencap", "-p")
    path = phone_dir / f"{name}.png"
    path.write_bytes(raw)
    if show:
        picture = Image.open(path)
        small = picture.resize((int(picture.width * scale), int(picture.height * scale)))
        image(small)
    return path


def tap(x, y):
    adb("shell", "input", "tap", str(int(x)), str(int(y)))


def swipe(x1, y1, x2, y2, milliseconds=300):
    adb("shell", "input", "swipe", str(int(x1)), str(int(y1)), str(int(x2)), str(int(y2)), str(int(milliseconds)))


def overpass(query, endpoint="https://overpass-api.de/api/interpreter", timeout=40, agent="SPAN field companion (SHM capstone)"):
    body = ("data=" + urllib.parse.quote(query)).encode("ascii")
    request = urllib.request.Request(endpoint, data=body, method="POST")
    request.add_header("User-Agent", agent)
    request.add_header("Content-Type", "application/x-www-form-urlencoded")
    started = time.time()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read()
            return {"status": response.status, "seconds": round(time.time() - started, 2), "bytes": len(payload), "payload": payload}
    except Exception as problem:
        detail = ""
        if hasattr(problem, "read"):
            try:
                detail = problem.read()[:300].decode("utf-8", "replace")
            except Exception:
                detail = ""
        return {"error": repr(problem), "seconds": round(time.time() - started, 2), "detail": detail}
