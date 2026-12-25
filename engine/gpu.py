#!/usr/bin/env python3
"""GPU Switchboard: hand heavy jobs to free cloud GPU hours on your own account.

    gpu login                       connect your free GPU account (opens an Allow page once)
    gpu hours                       free GPU hours used and left this week
    gpu run sort --data FILE --labels FILE [--text-col COL] [--id-col COL] [--try N] [--cpu]
                                    hand over a job; returns at once, the job runs in the cloud
    gpu status [JOB]                how your jobs are doing (default: all unfinished)
    gpu collect [JOB]               download finished results into the job's output folder
    gpu jobs                        list every job
    gpu clean JOB                   delete a finished job's uploaded data from the cloud
    gpu dash [--no-open]            build and open your usage page (local file, nothing hosted)

Today the GPU source is Kaggle, driven through its official command-line tool.
Everything about a job is kept in ~/.gpu-switchboard/jobs/<job>/.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home() / ".gpu-switchboard"
JOBS = HOME / "jobs"
RECIPES = Path(__file__).resolve().parent.parent / "recipes"
FINAL = {"COMPLETE", "ERROR", "CANCEL_ACKNOWLEDGED", "CANCELLED"}


# ---------- talking to the GPU source ----------

def ensure_connector() -> None:
    """Install the provider's official command-line tool the first time it's needed."""
    import importlib.util
    if importlib.util.find_spec("kaggle") is None:
        print("First run: installing the GPU connector...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "kaggle"], check=True)


def kg(*args: str, check: bool = True) -> str:
    """Run the provider's command-line tool and return its output."""
    ensure_connector()
    r = subprocess.run([sys.executable, "-m", "kaggle", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    if check and r.returncode != 0:
        raise SystemExit(f"GPU source said:\n{out.strip()}")
    return out


def username() -> str:
    for line in kg("config", "view").splitlines():
        if "username:" in line:
            name = line.split(":", 1)[1].strip()
            if name and name != "None":
                return name
    raise SystemExit("Not connected yet. Run: gpu login")


def quota() -> dict:
    rows = json.loads(kg("quota", "--format", "json"))
    for r in rows if isinstance(rows, list) else [rows]:
        if str(r.get("resource", "")).upper() == "GPU":
            return r
    raise SystemExit("Couldn't read your GPU hours.")


def status_of(kernel: str) -> str:
    out = kg("kernels", "status", kernel, check=False)
    for word in ("COMPLETE", "ERROR", "RUNNING", "QUEUED", "CANCEL_ACKNOWLEDGED", "CANCELLED"):
        if word in out:
            return word
    return "UNKNOWN: " + out.strip()[:120]


# ---------- job records ----------

def save(job: dict) -> None:
    (JOBS / job["id"]).mkdir(parents=True, exist_ok=True)
    (JOBS / job["id"] / "job.json").write_text(json.dumps(job, indent=2), encoding="utf-8")


def load(job_id: str | None = None) -> list[dict]:
    jobs = sorted((json.loads(p.read_text(encoding="utf-8")) for p in JOBS.glob("*/job.json")),
                  key=lambda j: j["created"])
    if job_id:
        jobs = [j for j in jobs if j["id"] == job_id or j["id"].endswith(job_id)]
        if not jobs:
            raise SystemExit(f"No job called {job_id}. See: gpu jobs")
    return jobs


def now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


# ---------- reading the user's files ----------

def read_rows(path: Path, text_col: str | None, id_col: str | None, limit: int | None):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        if not text_col:
            for guess in ("text", "review", "body", "content", "comment", "selftext", "message"):
                if guess in cols:
                    text_col = guess
                    break
            else:
                raise SystemExit(f"Which column has the text? Pass --text-col. Columns: {', '.join(cols)}")
        if text_col not in cols:
            raise SystemExit(f"No column '{text_col}'. Columns: {', '.join(cols)}")
        out = []
        for i, row in enumerate(reader):
            if limit and i >= limit:
                break
            rid = row.get(id_col) if id_col else str(i)
            out.append({"id": rid, "text": (row.get(text_col) or "").strip()})
    return out, text_col


def read_labels(path: Path) -> list[dict]:
    """One category per line: 'Name' or 'Name: what it covers'. Or a JSON list of {name, description}."""
    raw = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        return json.loads(raw)
    cats = []
    for line in raw.splitlines():
        line = line.strip().lstrip("-•* ").strip()
        if not line or line.startswith("#"):
            continue
        name, _, desc = line.partition(":")
        cats.append({"name": name.strip(), "description": (desc.strip() or name.strip())})
    if not cats:
        raise SystemExit(f"No categories found in {path}")
    return cats


# ---------- commands ----------

def cmd_login(_):
    ensure_connector()
    subprocess.run([sys.executable, "-m", "kaggle", "auth", "login"])
    print(f"Connected as {username()}.")


def cmd_hours(_):
    q = quota()
    print(f"Free GPU time this week: {q['remaining']} left of {q['total']} (used {q['used']}).")
    print(f"Refills: {str(q.get('refreshAt', '?'))[:16].replace('T', ' ')} UTC")


def cmd_run(a):
    recipe = RECIPES / a.recipe / "job.py"
    if not recipe.exists():
        have = ", ".join(sorted(p.name for p in RECIPES.iterdir() if (p / "job.py").exists()))
        raise SystemExit(f"No recipe '{a.recipe}' yet. Available: {have}")
    user = username()
    data = Path(a.data).resolve()
    rows, text_col = read_rows(data, a.text_col, a.id_col, a.try_rows)
    cats = read_labels(Path(a.labels).resolve())
    out_dir = Path(a.out).resolve() if a.out else data.parent / f"{data.stem}_gpu"

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    jid = f"gs-{a.recipe}-{stamp}"
    jdir = JOBS / jid
    ds, kd = jdir / "dataset", jdir / "kernel"
    ds.mkdir(parents=True)
    kd.mkdir()

    with (ds / "rows.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "text"])
        w.writeheader()
        w.writerows(rows)
    (ds / "categories.json").write_text(json.dumps(cats, indent=1), encoding="utf-8")
    (ds / "dataset-metadata.json").write_text(json.dumps(
        {"title": jid, "id": f"{user}/{jid}", "licenses": [{"name": "other"}]}), encoding="utf-8")
    shutil.copy(recipe, kd / "job.py")
    (kd / "kernel-metadata.json").write_text(json.dumps({
        "id": f"{user}/{jid}-run", "title": f"{jid}-run", "code_file": "job.py",
        "language": "python", "kernel_type": "script", "is_private": True,
        "enable_gpu": not a.cpu, "enable_internet": True,
        "machine_shape": "" if a.cpu else "NvidiaTeslaT4",
        "dataset_sources": [f"{user}/{jid}"], "competition_sources": [],
        "kernel_sources": [], "model_sources": []}, indent=1), encoding="utf-8")

    job = {"id": jid, "recipe": a.recipe, "created": now(), "data": str(data), "text_col": text_col,
           "id_col": a.id_col, "rows": len(rows), "categories": len(cats), "out": str(out_dir),
           "kernel": f"{user}/{jid}-run", "dataset": f"{user}/{jid}", "gpu": not a.cpu,
           "status": "UPLOADING"}
    save(job)

    print(f"Uploading {len(rows):,} rows privately...")
    kg("datasets", "create", "-p", str(ds))
    for _ in range(60):
        if "ready" in kg("datasets", "status", job["dataset"], check=False).lower():
            break
        time.sleep(5)
    else:
        raise SystemExit("The upload didn't finish processing in 5 minutes. Try: gpu status " + jid)

    kg("kernels", "push", "-p", str(kd))
    job.update(status="QUEUED", handed_over=now())
    save(job)
    print(f"Handed over: {jid}")
    print(f"  {len(rows):,} rows x {len(cats)} categories on {'2 x T4 GPU' if job['gpu'] else 'a CPU (test)'}")
    print("  You can close the laptop. Check with: gpu status  |  fetch with: gpu collect")
    if a.wait:
        wait_for(job)


def wait_for(job: dict, every: int = 30):
    print("Waiting... (Ctrl-C stops waiting, not the job)")
    last = None
    while True:
        s = status_of(job["kernel"])
        if s != last:
            print(f"  {datetime.now():%H:%M} {s.lower()}")
            last = s
        if s in FINAL:
            break
        time.sleep(every)
    job["status"] = s
    save(job)
    if s == "COMPLETE":
        collect(job)


def cmd_status(a):
    jobs = load(a.job) if a.job else [j for j in load() if j["status"] not in FINAL | {"COLLECTED"}]
    if not jobs:
        print("No unfinished jobs. See all with: gpu jobs")
        return
    for j in jobs:
        if j["status"] not in ("COLLECTED",):
            j["status"] = status_of(j["kernel"])
            save(j)
        hint = {"QUEUED": "waiting for a free GPU (doesn't use your hours)", "RUNNING": "running now",
                "COMPLETE": "done, run: gpu collect", "ERROR": "failed, run: gpu collect to get the log",
                "COLLECTED": f"results in {j['out']}"}.get(j["status"], "")
        print(f"{j['id']}  {j['status'].lower():9}  {j['rows']:,} rows  {hint}")
    if a.wait:
        for j in jobs:
            if j["status"] not in FINAL | {"COLLECTED"}:
                wait_for(j)


def collect(job: dict):
    jdir = JOBS / job["id"]
    res = jdir / "results"
    res.mkdir(exist_ok=True)
    kg("kernels", "output", job["kernel"], "-p", str(res), check=False)
    out = Path(job["out"])
    out.mkdir(parents=True, exist_ok=True)
    log = res / "run_log.json"
    tagged = res / "rows_tagged.csv"
    if not tagged.exists():
        logs = list(res.glob("*.log"))
        if logs:
            shutil.copy(logs[0], out / "job_log.txt")
        raise SystemExit(f"No results came back. The job's log is in {out / 'job_log.txt'}")

    # merge the new columns back onto the user's own file, matched by id
    with tagged.open(encoding="utf-8") as f:
        extra = {r["id"]: r for r in csv.DictReader(f)}
    data = Path(job["data"])
    name = out / f"{data.stem}_sorted.csv"
    with data.open(encoding="utf-8-sig", newline="") as f, name.open("w", encoding="utf-8-sig", newline="") as g:
        reader = csv.DictReader(f)
        new_cols = ["categories", "top_category", "top_score"]
        w = csv.DictWriter(g, fieldnames=list(reader.fieldnames or []) + new_cols)
        w.writeheader()
        for i, row in enumerate(reader):
            rid = row.get(job["id_col"]) if job.get("id_col") else str(i)
            if rid in extra:
                w.writerow({**row, **{c: extra[rid].get(c, "") for c in new_cols}})
    for fname in ("category_counts.csv", "run_log.json"):
        if (res / fname).exists():
            shutil.copy(res / fname, out / fname)
    (out / "all_scores.csv").write_bytes(tagged.read_bytes())

    info = json.loads(log.read_text()) if log.exists() else {}
    job.update(status="COLLECTED", collected=now(), gpu_seconds=info.get("total_seconds"))
    save(job)
    print(f"Collected {job['id']} -> {out}")
    print(f"  {name.name}: your file with categories added")
    print("  category_counts.csv: how many rows per category")
    if info:
        print(f"  ran on {info.get('gpu') if info.get('gpu') not in (None, 'none') else 'a CPU'} in {info.get('total_seconds')} s")


def cmd_collect(a):
    jobs = load(a.job) if a.job else [j for j in load() if j["status"] not in ("COLLECTED",)]
    if not jobs:
        print("Nothing to collect.")
    for j in jobs:
        s = status_of(j["kernel"])
        if s in ("COMPLETE", "ERROR"):
            j["status"] = s
            collect(j)
        else:
            print(f"{j['id']} is {s.lower()}, not finished yet.")


def cmd_jobs(_):
    for j in load():
        print(f"{j['id']}  {j['status'].lower():9}  {j['rows']:,} rows  -> {j['out']}")


def cmd_clean(a):
    for j in load(a.job):
        print(kg("datasets", "delete", j["dataset"], "-y", check=False).strip() or f"Deleted {j['dataset']}")


def cmd_dash(a):
    import dash
    try:
        q, user = quota(), username()
    except SystemExit as err:
        print(f"Couldn't check your hours ({str(err).splitlines()[0]}); showing job history only.")
        q, user = None, None
    page = dash.build(load(), JOBS, q, user, HOME / "dashboard.html")
    print(f"Usage page: {page}")
    if not a.no_open:
        dash.open_page(page)


def main():
    p = argparse.ArgumentParser(prog="gpu", description="A graphics card for people who don't have one.")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("login").set_defaults(fn=cmd_login)
    sub.add_parser("hours").set_defaults(fn=cmd_hours)
    r = sub.add_parser("run")
    r.add_argument("recipe", help="job type, e.g. sort")
    r.add_argument("--data", required=True, help="your CSV file")
    r.add_argument("--labels", required=True, help="categories: one per line, 'Name: what it covers'")
    r.add_argument("--text-col", help="column with the text (guessed if left out)")
    r.add_argument("--id-col", help="column that identifies each row (row number if left out)")
    r.add_argument("--out", help="folder for results (default: next to your file)")
    r.add_argument("--try", dest="try_rows", type=int, help="only the first N rows, to check before a full run")
    r.add_argument("--cpu", action="store_true", help="test on a CPU instead (no GPU queue, slower)")
    r.add_argument("--wait", action="store_true", help="stay and collect when it's done")
    r.set_defaults(fn=cmd_run)
    s = sub.add_parser("status")
    s.add_argument("job", nargs="?")
    s.add_argument("--wait", action="store_true")
    s.set_defaults(fn=cmd_status)
    c = sub.add_parser("collect")
    c.add_argument("job", nargs="?")
    c.set_defaults(fn=cmd_collect)
    sub.add_parser("jobs").set_defaults(fn=cmd_jobs)
    k = sub.add_parser("clean")
    k.add_argument("job")
    k.set_defaults(fn=cmd_clean)
    d = sub.add_parser("dash")
    d.add_argument("--no-open", action="store_true", help="build the page but don't open it")
    d.set_defaults(fn=cmd_dash)
    a = p.parse_args()
    JOBS.mkdir(parents=True, exist_ok=True)
    a.fn(a)


if __name__ == "__main__":
    main()
