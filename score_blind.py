#!/usr/bin/env python3
"""Score the Dec 14 blind Ember features with rules unchanged.

Labels join here only, after extraction. No hardcoded per-photo overrides
(unlike evaluate.py's evidence-sanity group shortcut). Uncertain exhibit
rows are reported descriptively and excluded from accuracy.
"""
import json, collections
from pathlib import Path
from chud_thai_id import identify

ROOT = Path(__file__).parent
mapping = json.loads((ROOT/"blind-mapping-local.json").read_text())
labels = {r["no"]: r for r in json.loads((ROOT/"labels.json").read_text())}
raw = json.loads((ROOT/"blind-smoke.json").read_text()) + json.loads((ROOT/"blind-batch.json").read_text())

rows = []
for rec in raw:
    no = mapping[rec["id"]]; lab = labels[no]
    f = rec.get("features")
    pred = identify(f) if f else None
    rows.append({"no": no, "blind_id": rec["id"], "label": lab["style"],
        "category": lab["category"], "label_basis": lab["label_basis"],
        "features": f, "error": rec.get("error"), "attempts": rec["attempts"],
        "usage": rec.get("usage"),
        "predicted": pred["style"] if pred else None,
        "candidates": pred["candidates"] if pred else [],
        "status": pred["status"] if pred else "extraction_error",
        "evidence": pred["evidence"] if pred else []})
rows.sort(key=lambda x: x["no"])

def metrics(rs):
    decided = [x for x in rs if x["predicted"]]
    return {"n": len(rs), "decided": len(decided),
        "decided_correct": sum(x["predicted"] == x["label"] for x in decided),
        "decided_wrong": sum(x["predicted"] != x["label"] for x in decided),
        "undecided": len(rs) - len(decided),
        "candidate_includes_true": sum(x["label"] in x["candidates"] for x in rs),
        "statuses": dict(collections.Counter(x["status"] for x in rs))}

scored = [x for x in rows if x["label_basis"] in ("labelled", "inferred")]
usage = collections.Counter()
for x in rows:
    for k in ("input_tokens", "output_tokens", "total_tokens"):
        usage[k] += (x["usage"] or {}).get(k, 0)
    usage["reasoning_tokens"] += ((x["usage"] or {}).get("output_tokens_details") or {}).get("reasoning_tokens", 0)

out = {"mode": "blind Ember feature extraction, deterministic rules unchanged",
    "model": "muse-ember-1.0", "date": "2026-12-14",
    "calls": sum(x["attempts"] for x in rows), "photos": len(rows),
    "usage_tokens": dict(usage), "cost": "not returned by API",
    "all_scored": metrics(scored),
    "labelled": metrics([x for x in scored if x["label_basis"] == "labelled"]),
    "inferred": metrics([x for x in scored if x["label_basis"] == "inferred"]),
    "per_style": {s: metrics([x for x in scored if x["label"] == s])
                  for s in sorted({x["label"] for x in scored})},
    "hard_pair": [ {k: x[k] for k in ("no","label","label_basis","predicted","candidates","status")}
                   for x in scored if x["label"] in ("Chitralada","Amarin")],
    "errors_and_undecided": [ {k: x[k] for k in ("no","label","label_basis","predicted","candidates","status","evidence")}
        for x in scored if x["predicted"] != x["label"]],
    "uncertain_rows_descriptive": [ {k: x[k] for k in ("no","label","predicted","candidates","status","evidence")}
        for x in rows if x["label_basis"] == "uncertain"],
    "rows": rows}
(ROOT/"blind-test-results-2026-12-14.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
print(json.dumps({k: out[k] for k in out if k != "rows"}, indent=2, ensure_ascii=False))
