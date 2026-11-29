
def write_lf(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.replace("\r\n", "\n").encode("utf-8"))
    return len(content)


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def file_url(path, query=""):
    return Path(path).resolve().as_uri() + (("?" + query) if query else "")


def edge_run(arguments, timeout=200):
    """Edge headless through PowerShell's Start-Process (a direct subprocess call returns at once on this PC).
    The process is stopped after `timeout` seconds."""
    profile = Path(tempfile.mkdtemp(prefix="shm-edge-"))
    out_file = work_dir / "edge-stdout.txt"
    err_file = work_dir / "edge-stderr.txt"
    for stale in (out_file, err_file):
        if stale.exists():
            stale.unlink()
    quoted = []
    for argument in ["--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--hide-scrollbars",
                     f"--user-data-dir={profile}"] + list(arguments):
        quoted.append("'" + argument.replace("'", "''") + "'")
    script = (
        f"$p = Start-Process -FilePath '{EDGE}' -ArgumentList @({','.join(quoted)}) "
        f"-RedirectStandardOutput '{out_file}' -RedirectStandardError '{err_file}' -PassThru -NoNewWindow; "
        f"if (-not $p.WaitForExit({int(timeout * 1000)})) {{ "
        "Get-CimInstance Win32_Process -Filter \"Name = 'msedge.exe'\" | Where-Object { $_.CommandLine -match '" + profile.name + "' } | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; exit 99 }; exit $p.ExitCode"
    )
    started = time.time()
    ran = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=timeout + 30)
    stdout = out_file.read_text(encoding="utf-8", errors="replace") if out_file.exists() else ""
    return stdout, ran.returncode, round(time.time() - started, 1)


def screenshot(url, name, width=1600, height=1000, budget_ms=8000, timeout=100):
    target = work_dir / name
    if target.exists():
        target.unlink()
    _, code, seconds = edge_run([f"--window-size={width},{height}", f"--virtual-time-budget={budget_ms}", f"--screenshot={target}", url], timeout)
    return target, code, seconds


def show(path, max_side=1500):
    picture = Image.open(path)
    picture.thumbnail((max_side, max_side))
    image(picture)

def cdp(plan, port=9377, timeout=180):
    """Runs a plan (list of steps) in a headless Edge through the DevTools protocol, in real time."""
    profile = Path(tempfile.mkdtemp(prefix="shm-edge-"))
    plan_file = work_dir / "plan.json"
    plan_file.write_text(json.dumps(plan), encoding="utf-8")
    arguments = ["--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--hide-scrollbars",
                 f"--user-data-dir={profile}", f"--remote-debugging-port={port}", "--remote-allow-origins=*", "about:blank"]
    quoted = ",".join("'" + argument.replace("'", "''") + "'" for argument in arguments)
    launch = f"$p = Start-Process -FilePath '{EDGE}' -ArgumentList @({quoted}) -PassThru -WindowStyle Hidden; $p.Id"
    started = subprocess.run(["powershell", "-NoProfile", "-Command", launch], capture_output=True, text=True, timeout=60)
    try:
        ran = subprocess.run(["node", str(work_dir / "cdp.mjs"), str(port), str(plan_file)], capture_output=True, text=True, timeout=timeout,
                             encoding="utf-8", errors="replace")
        output = ran.stdout.strip() or ran.stderr.strip()
    finally:
        stop = ("Get-CimInstance Win32_Process -Filter \"Name = 'msedge.exe'\" | Where-Object { $_.CommandLine -match '" + profile.name +
                "' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }")
        subprocess.run(["powershell", "-NoProfile", "-Command", stop], capture_output=True, text=True, timeout=60)
    try:
        return json.loads(output)
    except Exception:
        return {"raw": output[-3000:]}

def start_server(port=8765):
    command = (f"$p = Start-Process -FilePath '{PYTHON}' -ArgumentList @('\"{simulator_dir / 'serve.py'}\"','{port}','--no-browser') "
               "-PassThru -WindowStyle Hidden; $p.Id")
    ran = subprocess.run(["powershell", "-NoProfile", "-Command", command], capture_output=True, text=True, timeout=60)
    return int(ran.stdout.strip().splitlines()[-1])


def stop_server(pid):
    subprocess.run(["powershell", "-NoProfile", "-Command", f"Stop-Process -Id {pid} -Force -ErrorAction SilentlyContinue"], capture_output=True, text=True, timeout=60)
