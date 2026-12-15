#!/usr/bin/env python3
"""DINO nearest-reference evidence -- retrieval, never a trained classifier.

Honest status Dec 14: torch/transformers are optional dependencies, so
encoding is NOT run or faked. Index/search over supplied embeddings works.
Next step: run encode() on Modal/local GPU with DINO_MODEL_ID set to an
approved DINOv2/DINOv3 repo, index Ed's whole-garment reference paths, and
show nearest neighbours beside the rule result for human verification.

Default reference set (Ed, Dec 14): Tier 1 only -- Ed's owned exhibit whole
garments marked dino_reference_eligible in labels.json (labelled or inferred).
Uncertain rows, details, placards/screenshots, article and commercial images
are excluded by default; commercial images are never a reference basis.
"""
import json, math, os
from pathlib import Path
ROOT=Path(__file__).parent
def exhibit_references():
    return [r for r in json.loads((ROOT/"labels.json").read_text()) if r.get("dino_reference_eligible") and r.get("evidence_tier")==1]
def build_exhibit_index():
    return [{**r,"embedding":encode(str(ROOT/r["path"]))} for r in exhibit_references()]
def status():
    try:
        import torch, transformers; deps=True
    except Exception: deps=False
    return {"dependencies_installed":deps,"model_id_env":os.environ.get("DINO_MODEL_ID"),
            "ready":bool(deps and os.environ.get("DINO_MODEL_ID"))}
def encode(path):
    if not status()["ready"]: raise RuntimeError(f"DINO not ready: {status()}")
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModel
    mid=os.environ["DINO_MODEL_ID"]
    proc=AutoImageProcessor.from_pretrained(mid); model=AutoModel.from_pretrained(mid).eval()
    inputs=proc(images=Image.open(path).convert("RGB"),return_tensors="pt")
    with torch.no_grad(): out=model(**inputs)
    v=out.last_hidden_state[:,0].squeeze().tolist()
    return v
def cosine(a,b):
    d=sum(x*y for x,y in zip(a,b)); n=math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
    return d/n if n else 0.0
def nearest(query,index,k=3,exhibit_only=True):
    if exhibit_only: index=[e for e in index if e.get("evidence_tier")==1 and e.get("dino_reference_eligible")]
    return sorted(({"score":cosine(query,e["embedding"]),**{x:e[x] for x in e if x!="embedding"}}
                   for e in index),key=lambda x:-x["score"])[:k]
if __name__=="__main__": print(json.dumps({**status(),"default_references":"Tier 1 Ed exhibit only","eligible":len(exhibit_references())},indent=2))
