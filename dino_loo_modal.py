#!/usr/bin/env python3
"""DINO leave-one-out retrieval test, Dec 14 2026 (Ed authorized).

Tier 1 only: the 32 dino_reference_eligible exhibit rows in labels.json.
No QSMT/NBT/commercial images. Originals are read in place, EXIF-transposed,
padded to square (neutral grey, so the full frame survives the model's square
input instead of a centre crop), resized to 512px JPEG in memory only, and
sent transiently to one Modal T4 container. No images or raw vectors are
written to the deliverable; only neighbours/scores/summaries.

Model: facebook/dinov2-large (DINOv2 ViT-L/14, Apache-2.0, ungated), CLS
token, L2-normalized -- the proven Provenance v0 route/cache. DINOv3 access
was approved Dec 2 (all 13 repos incl. ViT-L), but records say an HF access
token for Modal was still the remaining step, and `modal secret list` on
Dec 14 showed only `meta-model-api` (names only checked). Gated DINOv3
weights therefore cannot be pulled on Modal yet; do not fake it.

Ensemble groups below were verified Dec 14 by viewing all 32 photos
(distinctive garment colour/pattern/jewellery + matching label evidence):
repeated photos of the same displayed ensemble. #9 Amarin vs #47/#50
Chitralada (different sinh) and #10 vs #18 Boromphiman (different top/sinh)
were checked closely and are NOT grouped. Background garments still leak
(e.g. #7/#8 share a scene); ensemble exclusion does not remove that.

Run: modal run dino_loo_modal.py
"""
import io, json, math
from collections import defaultdict
from pathlib import Path
import modal

MODEL = "facebook/dinov2-large"
app = modal.App("chud-thai-dino-loo")
image = (modal.Image.debian_slim(python_version="3.11")
         .pip_install("torch", "transformers>=4.38", "pillow"))
hf_cache = modal.Volume.from_name("provenance-hf-cache", create_if_missing=True)

ENSEMBLES = [[11,12],[24,26,27],[28,30,32],[35,36,37],[39,40],[45,48],
             [47,50],[57,61],[65,68],[70,73],[74,75]]
CROPS = [11,28,37,48,61,65,73]  # blind-test closeup/unverifiable rows

@app.function(image=image, gpu="T4", timeout=900,
              volumes={"/root/.cache/huggingface": hf_cache})
def embed(items):
    import torch
    from PIL import Image
    from transformers import AutoImageProcessor, AutoModel
    device = "cuda" if torch.cuda.is_available() else "cpu"
    proc = AutoImageProcessor.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL).to(device).eval()
    out = {}
    with torch.no_grad():
        for no, data in items:
            im = Image.open(io.BytesIO(data)).convert("RGB")
            inp = proc(images=im, return_tensors="pt").to(device)
            cls = model(**inp).last_hidden_state[:, 0]
            vec = torch.nn.functional.normalize(cls, p=2, dim=1)[0]
            out[str(no)] = [float(x) for x in vec.cpu()]
    meta = {"model": MODEL, "device": device, "n": len(out),
            "dim": len(next(iter(out.values()))),
            "commit_hash": getattr(model.config, "_commit_hash", None)}
    print("EMBED_META", json.dumps(meta), flush=True)
    return meta, out

def prep(path):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    im = ImageOps.pad(im, (512, 512), color=(128, 128, 128))  # full frame, no EXIF
    b = io.BytesIO(); im.save(b, "JPEG", quality=88); return b.getvalue()

def cos(a, b):
    return sum(x*y for x, y in zip(a, b))  # both L2-normalized

def score(rows, vecs, exclude_ensemble=False):
    group = {n: set(g) for g in ENSEMBLES for n in g}
    res = []
    for q in rows:
        banned = group.get(q["no"], {q["no"]}) if exclude_ensemble else {q["no"]}
        pool = [r for r in rows if r["no"] not in banned]
        ranked = sorted(pool, key=lambda r: -cos(vecs[str(q["no"])], vecs[str(r["no"])]))
        neigh = [{"no": r["no"], "style": r["style"], "label_basis": r["label_basis"],
                  "cosine": round(cos(vecs[str(q["no"])], vecs[str(r["no"])]), 4),
                  "same_ensemble": r["no"] in group.get(q["no"], set())}
                 for r in ranked[:3]]
        res.append({"no": q["no"], "style": q["style"], "label_basis": q["label_basis"],
                    "crop_blind_test": q["no"] in CROPS,
                    "same_style_in_pool": any(r["style"] == q["style"] for r in pool),
                    "top1_style_match": neigh[0]["style"] == q["style"],
                    "top3_style_match": any(n["style"] == q["style"] for n in neigh),
                    "neighbours": neigh})
    return res

def agg(res):
    def s(rs): return {"n": len(rs),
        "top1": sum(r["top1_style_match"] for r in rs),
        "top3": sum(r["top3_style_match"] for r in rs)}
    by = defaultdict(list)
    for r in res: by[r["style"]].append(r)
    return {"overall": s(res),
            "same_style_possible_only": s([r for r in res if r["same_style_in_pool"]]),
            "labelled": s([r for r in res if r["label_basis"] == "labelled"]),
            "inferred": s([r for r in res if r["label_basis"] == "inferred"]),
            "crops_blind_test": s([r for r in res if r["crop_blind_test"]]),
            "whole_blind_test": s([r for r in res if not r["crop_blind_test"]]),
            "per_style": {k: s(v) for k, v in sorted(by.items())}}

@app.local_entrypoint()
def main():
    root = Path(__file__).parent
    rows = [r for r in json.loads((root/"labels.json").read_text())
            if r.get("dino_reference_eligible") and r.get("evidence_tier") == 1]
    assert len(rows) == 32, len(rows)
    items = [(r["no"], prep(root/r["path"])) for r in rows]
    print("sending", len(items), "512px transient JPEGs,", sum(len(b) for _, b in items), "bytes")
    meta, vecs = embed.remote(items)
    assert len(vecs) == 32
    loo, ens = score(rows, vecs), score(rows, vecs, exclude_ensemble=True)
    # Near-duplicate check: highest cross-row cosines, with ensemble flag.
    group = {n: set(g) for g in ENSEMBLES for n in g}
    pairs = sorted(({"a": a["no"], "b": b["no"], "cosine": round(cos(vecs[str(a["no"])], vecs[str(b["no"])]), 4),
                     "same_ensemble": b["no"] in group.get(a["no"], set()),
                     "styles": [a["style"], b["style"]]}
                    for i, a in enumerate(rows) for b in rows[i+1:]),
                   key=lambda p: -p["cosine"])
    out = {"date": "2026-12-14", "meta": meta,
           "model_reason": "DINOv3 gated; approved Dec 2 but no HF token/secret on Modal (secret names checked Dec 14: only meta-model-api). DINOv2-large ungated, proven Provenance cache/route.",
           "preprocessing": "EXIF transpose, neutral-grey pad to square, 512px JPEG in memory; model processor to its square input; CLS token, L2-normalized, cosine",
           "ensemble_groups_visually_verified": ENSEMBLES,
           "crops_from_blind_test": CROPS,
           "leave_one_out": {"summary": agg(loo), "rows": loo},
           "ensemble_excluded": {"summary": agg(ens), "rows": ens},
           "highest_pairs": pairs[:20],
           "highest_non_ensemble_pairs": [p for p in pairs if not p["same_ensemble"]][:10]}
    (root/"dino-loo-results-2026-12-14.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps({"meta": meta, "loo": agg(loo), "ensemble_excluded": agg(ens)}, indent=2))
