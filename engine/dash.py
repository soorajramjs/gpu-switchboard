"""`gpu dash`: a usage page built on your own laptop from your own job records.

Nothing is hosted and no key goes into the page. It reads:
  - ~/.gpu-switchboard/jobs/*/job.json (+ results/run_log.json), written by the engine
  - your weekly hours, asked live from the GPU source with the login already on this laptop
and writes ~/.gpu-switchboard/dashboard.html, then opens it.
"""
from __future__ import annotations

import html
import json
import webbrowser
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def _hours(v) -> float:
    try:
        return float(str(v).rstrip("h"))
    except ValueError:
        return 0.0


def _fmt(sec: float) -> str:
    if sec < 90:
        return f"{sec:.0f}s"
    if sec < 5400:
        return f"{sec / 60:.0f}m"
    return f"{sec / 3600:.1f}h"


def _run_log(jobs_dir: Path, job: dict) -> dict:
    p = jobs_dir / job["id"] / "results" / "run_log.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def build(jobs: list[dict], jobs_dir: Path, quota: dict | None, user: str | None, out: Path) -> Path:
    e = html.escape
    gpu_jobs = [j for j in jobs if j.get("gpu")]
    sw_sec = sum(j.get("gpu_seconds") or 0 for j in gpu_jobs)

    # top: the week
    if quota:
        total, used = _hours(quota.get("total")), _hours(quota.get("used"))
        left = _hours(quota.get("remaining"))
        mine = min(sw_sec / 3600, used)
        other = max(used - mine, 0)
        pct = lambda x: f"{100 * x / total:.1f}%" if total else "0%"
        refill = str(quota.get("refreshAt", ""))[:16].replace("T", " ")
        week = f"""
<div class="big"><b>{left:.1f}h</b> left of {total:.0f}h this week<span>refills {e(refill)} UTC</span></div>
<div class="bar"><i class="mine" style="width:{pct(mine)}"></i><i class="other" style="width:{pct(other)}"></i></div>
<div class="key"><span><i class="mine"></i>Switchboard jobs {mine:.2f}h</span>
<span><i class="other"></i>other use on this account {other:.2f}h</span><span><i></i>left {left:.2f}h</span></div>"""
    else:
        week = '<div class="big">Couldn\'t reach the GPU source just now. <span>Job history below is from this laptop.</span></div>'

    # where the hours went
    def group(key):
        g = defaultdict(float)
        for j in gpu_jobs:
            g[key(j)] += j.get("gpu_seconds") or 0
        return sorted(g.items(), key=lambda kv: -kv[1])

    def bars(rows):
        top = max((s for _, s in rows), default=0) or 1
        return "".join(f'<div class="row"><span title="{e(k)}">{e(k)}</span><div class="hb"><i style="width:{100 * s / top:.0f}%"></i></div><b>{_fmt(s)}</b></div>'
                       for k, s in rows) or '<p class="mute">No GPU jobs yet.</p>'

    by_recipe = bars(group(lambda j: j.get("recipe", "?")))
    by_folder = bars(group(lambda j: Path(j.get("out") or "?").parent.name or "?"))

    # job list
    rows = []
    for j in reversed(jobs):
        log = _run_log(jobs_dir, j)
        sec = j.get("gpu_seconds") or 0
        flags = []
        if not j.get("gpu"):
            flags.append("ran on CPU")
        if log.get("load_seconds") and log.get("total_seconds") and log["load_seconds"] / log["total_seconds"] > 0.5:
            flags.append("mostly model loading")
        if str(j.get("status", "")).upper() == "ERROR":
            flags.append("failed")
        per = f"{1000 * sec / j['rows']:.0f} ms" if sec and j.get("rows") else "–"
        rows.append(f"""<tr><td>{e(j['id'])}</td><td>{e(str(j.get('created', ''))[:16].replace('T', ' '))}</td>
<td>{e(j.get('recipe', ''))}</td><td>{e(str(j.get('status', '')).lower())}</td><td class="n">{j.get('rows', 0):,}</td>
<td class="n">{_fmt(sec) if sec else '–'}</td><td class="n">{per}</td><td>{e(log.get('model', ''))}</td>
<td class="flag">{e(' · '.join(flags))}</td></tr>""")

    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>GPU Switchboard · usage</title><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{{--die:#0c0b0a;--pkg:#16130f;--line:#2b251d;--copper:#b8743f;--copper-hi:#e0a36b;--txt:#ece4d6;--mute:#968a77;--cold:#1b2a36}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--die);color:var(--txt);font:14px/1.5 "IBM Plex Mono",ui-monospace,monospace}}
main{{max-width:1080px;margin:0 auto;padding:40px 24px}}
header{{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--line);padding-bottom:14px;margin-bottom:28px}}
h1{{font-size:15px;letter-spacing:.12em;text-transform:uppercase;color:var(--copper-hi);margin:0}}
h2{{font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin:0 0 14px}}
.mute,header span{{color:var(--mute);font-size:12px}}
section{{background:var(--pkg);border:1px solid var(--line);padding:22px;margin-bottom:18px}}
.big{{font-size:15px;margin-bottom:14px}}.big b{{font-size:34px;color:var(--copper-hi);font-weight:500;margin-right:8px}}.big span{{display:block;color:var(--mute);font-size:12px}}
.bar{{display:flex;height:14px;background:var(--cold);border:1px solid var(--line)}}.bar i{{display:block;height:100%}}
i.mine{{background:var(--copper)}}i.other{{background:#6b4a30}}
.key{{display:flex;gap:22px;margin-top:10px;font-size:12px;color:var(--mute);flex-wrap:wrap}}.key i{{display:inline-block;width:10px;height:10px;margin-right:6px;background:var(--cold);vertical-align:-1px}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}.two section{{margin:0 0 18px}}
.row{{display:grid;grid-template-columns:130px 1fr 54px;gap:10px;align-items:center;margin:6px 0}}.row span{{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.hb{{height:8px;background:var(--cold)}}.hb i{{display:block;height:100%;background:var(--copper)}}.row b{{font-weight:500;text-align:right}}
table{{width:100%;border-collapse:collapse;font-size:12px}}th{{text-align:left;color:var(--mute);font-weight:400;border-bottom:1px solid var(--line);padding:6px 8px}}
td{{padding:7px 8px;border-bottom:1px solid var(--line);white-space:nowrap}}td.n{{text-align:right}}td.flag{{color:var(--copper-hi)}}
@media(max-width:720px){{.two{{grid-template-columns:1fr}}section{{overflow-x:auto}}}}
</style></head><body><main>
<header><h1>GPU Switchboard · usage</h1><span>{e(user or 'account not checked')} · built {datetime.now().strftime('%d %b %Y, %H:%M')} on this laptop</span></header>
<section><h2>This week</h2>{week}</section>
<div class="two"><section><h2>Hours by job type</h2>{by_recipe}</section><section><h2>Hours by project folder</h2>{by_folder}</section></div>
<section><h2>Jobs ({len(jobs)})</h2><table><tr><th>job</th><th>started</th><th>type</th><th>status</th><th>rows</th><th>gpu time</th><th>per row</th><th>model</th><th></th></tr>
{''.join(rows) or '<tr><td colspan="9" class="mute">No jobs yet.</td></tr>'}</table></section>
<p class="mute">Made from ~/.gpu-switchboard on this laptop and your own GPU login. Nothing here is uploaded. Run <b>gpu dash</b> again to refresh.</p>
</main></body></html>"""
    out.write_text(page, encoding="utf-8")
    return out


def open_page(path: Path) -> None:
    webbrowser.open(path.as_uri())
