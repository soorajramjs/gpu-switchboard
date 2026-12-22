"""Recipe: sort rows into categories.

Every row is scored against every category with a cross-encoder (a model that reads the
row and the category description together and says how well they fit, 0 to 1).
A row gets every category above THRESHOLD; if none clears it, its best one if that clears
FALLBACK; otherwise "none".

Inputs (uploaded privately alongside the job):  rows.csv (columns: id, text)  +  categories.json
  categories.json = [{"name": "...", "description": "..."}, ...]
Outputs in /kaggle/working:  scores_*.npy chunks (for resuming), rows_tagged.csv,
  category_counts.csv, run_log.json
"""
import json, time, glob
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

T0 = time.time()
MODEL = "BAAI/bge-reranker-v2-m3"
THRESHOLD, FALLBACK = 0.5, 0.02  # this model scores low; 0.02 tested best on 1,036 real posts
CHUNK, BATCH, MAXLEN = 100, 32, 512
OUT = Path("/kaggle/working")

inp = Path(next(iter(glob.glob("/kaggle/input/**/rows.csv", recursive=True)))).parent
rows = pd.read_csv(inp / "rows.csv")
cats = json.loads((inp / "categories.json").read_text())
names = [c["name"] for c in cats]
queries = [f'{c["name"]}: {c["description"]}' for c in cats]

dev = "cuda" if torch.cuda.is_available() else "cpu"
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForSequenceClassification.from_pretrained(
    MODEL, torch_dtype=torch.float16 if dev == "cuda" else torch.float32).to(dev).eval()
t_load = time.time() - T0
print(f"model ready on {dev} in {t_load:.0f}s · {len(rows)} rows × {len(cats)} categories", flush=True)

@torch.no_grad()
def score(texts):
    pairs = [(q, t) for t in texts for q in queries]
    out = []
    for i in range(0, len(pairs), BATCH):
        b = tok(pairs[i:i + BATCH], padding=True, truncation="only_second",
                max_length=MAXLEN, return_tensors="pt").to(dev)
        out.append(torch.sigmoid(model(**b).logits.float().view(-1)).cpu().numpy())
    return np.concatenate(out).reshape(len(texts), len(queries))

texts = rows["text"].fillna("").astype(str).tolist()
for c, start in enumerate(range(0, len(texts), CHUNK)):
    f = OUT / f"scores_{c:04d}.npy"
    if f.exists():               # carry-over: never redo a finished chunk
        continue
    t = time.time()
    np.save(f, score(texts[start:start + CHUNK]))
    print(f"chunk {c} · rows {start}-{min(start + CHUNK, len(texts)) - 1} · {time.time() - t:.0f}s", flush=True)

S = np.concatenate([np.load(f) for f in sorted(OUT.glob("scores_*.npy"))])

def pick(s):
    hit = [names[j] for j in np.argsort(-s) if s[j] >= THRESHOLD]
    if hit:
        return hit
    j = int(np.argmax(s))
    return [names[j]] if s[j] >= FALLBACK else ["none"]

tags = [pick(s) for s in S]
res = rows.copy()
res["categories"] = ["; ".join(t) for t in tags]
res["top_category"] = [names[int(np.argmax(s))] for s in S]
res["top_score"] = S.max(1).round(3)
for j, n in enumerate(names):
    res[f"score: {n}"] = S[:, j].round(3)
res.drop(columns=["text"]).to_csv(OUT / "rows_tagged.csv", index=False)

counts = pd.Series([c for t in tags for c in t]).value_counts().rename_axis("category").reset_index(name="rows")
counts["share"] = (counts.rows / len(rows) * 100).round(1)
counts.to_csv(OUT / "category_counts.csv", index=False)

log = dict(recipe="sort", model=MODEL, device=dev,
           gpu=torch.cuda.get_device_name(0) if dev == "cuda" else "none",
           rows=len(rows), categories=len(cats), threshold=THRESHOLD, fallback=FALLBACK,
           load_seconds=round(t_load), total_seconds=round(time.time() - T0))
(OUT / "run_log.json").write_text(json.dumps(log, indent=2))
print("ALL DONE", json.dumps(log))
