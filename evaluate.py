#!/usr/bin/env python3
"""Evaluation harness. Photographs are not included; labels carry placeholder paths only.

WARNING: --from-evidence derives features from the labeler's own evidence
column. That is a rule-engine sanity check, NOT photo accuracy and NOT blind.
Real evaluation = run a VLM on the photos without labels, save feature JSON
keyed by manifest number, then: python3 evaluate.py --features that.json

Evidence hierarchy (Ed, Dec 14): Tier 1 Ed's owned exhibit photos are the
basis; Tier 2 exhibit QR sheets read; Tier 3 reliable Thai primary/scholarly/
museum articles for gaps/conflicts; Tier 4 English secondary. Commercial
internet images are comparison/rejects only. A prediction disagreeing with a
labelled exhibit row is flagged exhibit_conflict, never used to relabel it.
Uncertain rows stay uncertain in the reference labels.
"""
import argparse, json, re
from pathlib import Path
from chud_thai_id import identify
ROOT=Path(__file__).parent
def labels():
    return json.loads((ROOT/"labels.json").read_text())
def from_evidence(e):
    e=e.lower(); f={"image_type":"whole_garment","garment_count":1}
    f["sleeves"]="none" if "sleeveless" in e else "short" if "short-sleeve" in e else \
      "three_quarter" if "3/4" in e else "long" if "long" in e else "unknown"
    f["sabai_count"]=2 if ("over under-layer" in e or "layered over" in e) else \
      1 if ("sabai" in e and "no sabai" not in e and "no belt/sabai" not in e) else 0
    f["shoulder_bare"]="bare" in e; f["trousers"]="trousers" in e
    f["waist_sash"]="sash" in e; f["beaded_bodice"]="beaded" in e
    f["belt"]=False if "no belt" in e else True if "belt" in e else None
    return f
def main():
    p=argparse.ArgumentParser(); p.add_argument("--features"); p.add_argument("--from-evidence",action="store_true")
    p.add_argument("--write-labels",action="store_true"); a=p.parse_args()
    rows=labels()
    if a.write_labels: (ROOT/"labels.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    feats=json.loads(Path(a.features).read_text()) if a.features else {}
    out=[]
    for r in rows:
        if r["category"] not in ("style","mens","uncertain"): continue
        f=feats.get(str(r["no"])) or (from_evidence(r["evidence"]) if a.from_evidence else None)
        if f is None: continue
        if r["no"]==44: f={**f,"image_type":"group","garment_count":2}
        pred=identify(f); out.append({"no":r["no"],"label":r["style"],"category":r["category"],
            "label_basis":r["label_basis"],"evidence_tier":1,
            "exhibit_conflict":bool(r["label_basis"]=="labelled" and pred["style"] and pred["style"]!=r["style"]),
            "predicted":pred["style"],"candidates":pred["candidates"],"status":pred["status"]})
    decided=[x for x in out if x["predicted"]]
    print(json.dumps({"mode":"evidence-derived sanity, NOT blind accuracy" if a.from_evidence else "supplied features",
      "n":len(out),"decided":len(decided),"uncertain":len(out)-len(decided),
      "decided_matching_label":sum(x["predicted"]==x["label"] for x in decided),
      "by_label_basis":{b:sum(x["label_basis"]==b for x in out) for b in ("labelled","inferred","uncertain")},
      "exhibit_conflicts":[x["no"] for x in out if x["exhibit_conflict"]],
      "rows":out},indent=2,ensure_ascii=False))
if __name__=="__main__": main()
