#!/usr/bin/env python3
"""Score the Dec 15 POST-FIX REGRESSION/RETEST. NOT blind accuracy.

Same photos as the Dec 14 blind runs, prompt/schema/rules now carrying the
generic trap fixes, so the set is no longer pristine blind for prompt
design. Labels join here only. No per-photo overrides.
"""
import json, collections
from pathlib import Path
from chud_thai_id import identify

ROOT = Path(__file__).parent
CROPS = [11, 28, 37, 48, 61, 65, 73]  # torso/mid-skirt crops found Dec 14
mapping = json.loads((ROOT/"blind-mapping-local.json").read_text())
labels = {r["no"]: r for r in json.loads((ROOT/"labels.json").read_text())}
raw = json.loads((ROOT/"retest-post-fix-smoke.json").read_text()) + \
      json.loads((ROOT/"retest-post-fix-batch.json").read_text())
assert len(raw) == 38 and len({r["id"] for r in raw}) == 38, len(raw)

rows = []
for rec in raw:
    no = mapping[rec["id"]]; lab = labels[no]; f = rec.get("features")
    pred = identify(f) if f else None
    rows.append({"no": no, "neutral_id": rec["id"], "label": lab["style"],
        "category": lab["category"], "label_basis": lab["label_basis"],
        "known_crop_dec14": no in CROPS, "features": f, "error": rec.get("error"),
        "attempts": rec["attempts"], "usage": rec.get("usage"),
        "model_returned": rec.get("model_returned"),
        **({"cost": rec["cost"]} if "cost" in rec else {}),
        "predicted": pred["style"] if pred else None,
        "candidates": pred["candidates"] if pred else [],
        "status": pred["status"] if pred else "extraction_error",
        "evidence": pred["evidence"] if pred else [],
        "limits": pred["limits"] if pred else []})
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

def feat(x, k): return (x["features"] or {}).get(k)
failure_modes = {
    "image_type_reported_38": dict(collections.Counter(str(feat(x,"image_type")) for x in rows)),
    "sabai_count_38": dict(collections.Counter(str(feat(x,"sabai_count")) for x in rows)),
    "two_sabai_reported_nos": [x["no"] for x in rows if (feat(x,"sabai_count") or 0) >= 2],
    "pleated_beneath_true_nos": [x["no"] for x in rows if feat(x,"pleated_cloth_beneath_outer_sabai") is True],
    "pleated_beneath_null_nos": [x["no"] for x in rows if feat(x,"pleated_cloth_beneath_outer_sabai") is None],
    "sleeves_38": dict(collections.Counter(str(feat(x,"sleeves")) for x in rows)),
    "cuff_position_38": dict(collections.Counter(str(feat(x,"cuff_position")) for x in rows)),
    "ambiguous_plus_well_below_nos": [x["no"] for x in rows
        if feat(x,"sleeves") in ("ambiguous","unknown") and feat(x,"cuff_position") == "well_below_waist_hip"],
    "front_buttons_38": dict(collections.Counter(str(feat(x,"front_buttons")) for x in rows)),
    "schema_key_counts": dict(collections.Counter(len(x["features"] or {}) for x in rows)),
    "models_returned": dict(collections.Counter(str(x["model_returned"]) for x in rows)),
    "extraction_errors": [{"no": x["no"], "error": x["error"]} for x in rows if x["error"]],
}

frozen = {}
for name, fn in (("ember_1_0_blind", "blind-test-results-2026-12-14.json"),
                 ("ember_1_1_blind_frozen", "blind-test-ember-1-1-results-2026-12-14.json")):
    d = json.loads((ROOT/fn).read_text())
    frozen[name] = {"all_scored": d["all_scored"], "labelled": d["labelled"],
                    "inferred": d["inferred"], "calls": d["calls"],
                    "usage_tokens": d["usage_tokens"]}
prev = {x["no"]: x for x in json.loads(
    (ROOT/"blind-test-ember-1-1-results-2026-12-14.json").read_text())["rows"]}
changes = [{"no": x["no"], "label": x["label"], "label_basis": x["label_basis"],
            "was_1_1_blind": {"predicted": prev[x["no"]]["predicted"],
                              "candidates": prev[x["no"]]["candidates"],
                              "status": prev[x["no"]]["status"]},
            "now_post_fix": {"predicted": x["predicted"], "candidates": x["candidates"],
                             "status": x["status"]}}
           for x in rows if (prev[x["no"]]["predicted"], prev[x["no"]]["candidates"])
                             != (x["predicted"], x["candidates"])]

costs = [x["cost"] for x in rows if "cost" in x]
out = {"mode": "POST-FIX REGRESSION/RETEST -- same photos as Dec 14 blind runs, "
               "no longer pristine blind for prompt design; NOT blind or field accuracy",
    "model": "muse-ember-1.1",
    "model_id_verification": "GET https://api.meta.ai/v1/models via Modal secret "
        "meta-model-api, HTTP 200, muse-ember-1.1 present, re-verified Dec 15 before any image call",
    "date": "2026-12-15", "calls": sum(x["attempts"] for x in rows), "photos": len(rows),
    "usage_tokens_final_attempts": dict(usage),
    "cost": costs if costs else "not returned by API (reported free window through Dec 15 not independently verified; no $0 claim)",
    "all_scored": metrics(scored),
    "labelled": metrics([x for x in scored if x["label_basis"] == "labelled"]),
    "inferred": metrics([x for x in scored if x["label_basis"] == "inferred"]),
    "known_crops_dec14": metrics([x for x in scored if x["known_crop_dec14"]]),
    "whole_rest": metrics([x for x in scored if not x["known_crop_dec14"]]),
    "reported_cropped_garment": metrics([x for x in scored if feat(x,"image_type") == "cropped_garment"]),
    "reported_whole_garment": metrics([x for x in scored if feat(x,"image_type") == "whole_garment"]),
    "per_style": {s: metrics([x for x in scored if x["label"] == s])
                  for s in sorted({x["label"] for x in scored})},
    "hard_pair": [{k: x[k] for k in ("no","label","label_basis","predicted","candidates","status")}
                  for x in scored if x["label"] in ("Chitralada","Amarin")],
    "failure_modes": failure_modes,
    "frozen_blind_comparison": frozen,
    "prediction_changes_vs_1_1_blind": changes,
    "errors_and_undecided": [{k: x[k] for k in ("no","label","label_basis","predicted","candidates","status","evidence")}
                             for x in scored if x["predicted"] != x["label"]],
    "uncertain_rows_descriptive": [{k: x[k] for k in ("no","label","predicted","candidates","status","evidence")}
                                   for x in rows if x["label_basis"] == "uncertain"],
    "rows": rows}
(ROOT/"retest-post-fix-results-2026-12-15.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
print(json.dumps({k: out[k] for k in out if k not in ("rows",)}, indent=2, ensure_ascii=False))
