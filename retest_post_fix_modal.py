#!/usr/bin/env python3
"""POST-FIX REGRESSION/RETEST -- NOT blind accuracy (Dec 15, 2026).

Same 38 exhibit photos / neutral IDs as the Dec 14 blind runs, but the
prompt/schema/rules now carry the generic post-test trap fixes, so these
photos are no longer pristine blind for prompt design. Numbers from this
run are a labelled regression/retest only, never blind or field accuracy.

Protocol kept from the blind runs: Modal secret `meta-model-api` (key never
printed/stored), exact model ID re-verified from GET /v1/models before any
image call, generic sanitized prompt (no style names), signage ignored, no
labels/paths/EXIF/captions/per-photo hints in calls, 1024px JPEG in transit,
one image per Modal input, smoke one photo first. No per-photo tuning, no
hardcoded overrides. Cost recorded only if the API returns it; the reported
Ember 1.1 free window through Dec 15 was not independently verified.
"""
import base64, io, json, os, urllib.request, urllib.error
from pathlib import Path
import modal

app = modal.App("chud-thai-post-fix-retest")
MODEL = "muse-ember-1.1"
PROMPT = (
 "Inspect this garment photo. Do NOT name or guess any dress style. Ignore "
 "all text, signage, cards, placards and labels in the image completely; "
 "never transcribe them. Assess the single principal garment in the "
 "centre/foreground; background partial garments do not count. If two or "
 "more garments are equally prominent, image_type is group. "
 "Return ONLY a JSON object, no markdown, with exactly these keys: "
 "image_type (whole_garment/cropped_garment/closeup/scrap/placard/group/unknown), "
 "garment_count (integer), sleeves (none/short/three_quarter/long/unknown/ambiguous), "
 "collar (round/standing/strapless/other/unknown), sabai_count (integer or null), "
 "shoulder_bare (true/false/null), belt (true/false/null), "
 "front_buttons (integer or null), joined_top_skirt (true/false/null), "
 "front_pleats_hanging_panel (true/false/null), beaded_bodice (true/false/null), "
 "trousers (true/false/null), waist_sash (true/false/null), cuff_slits (true/false/null), "
 "cuff_position (above_waist/at_or_near_waist/well_below_waist_hip/not_visible/unknown), "
 "pleated_cloth_beneath_outer_sabai (true/false/null), "
 "visible_limits (array of strings), "
 "textile_closeup (object, {} unless a readable weave close-up is present), "
 "colors (array of strings), notes (string). "
 "Use null when not visible. Never guess material, region, age, or "
 "construction hidden from camera. Image-type rule: whole_garment only when "
 "essentially the full garment including hem is in frame; cropped_garment "
 "when one garment bodice/torso and waist area are visible but hem or lower "
 "construction is out of frame (list what is missing in visible_limits; a "
 "crop is not a whole garment, but still report the visible bodice "
 "construction); closeup/scrap when only fabric or a detail shows, with no "
 "bodice construction. Sabai-count trap: do not count a contrasting back "
 "fall, reverse side, or possible lining of a single shoulder cloth as a "
 "second sabai. Rebalance: a pleated contrasting cloth with its own edge "
 "and drape beneath an embroidered outer shoulder cloth IS a second sabai "
 "even if it also falls at the back - set pleated_cloth_beneath_outer_sabai "
 "true and count two; a back fall, reverse, or lining alone, with no "
 "separately edged pleated cloth under the outer cloth at shoulder or "
 "bodice, is not a second sabai. If you cannot tell whether a separate "
 "pleated cloth is present, pleated_cloth_beneath_outer_sabai null and "
 "sabai_count null, and explain in notes. Camouflaged-sabai trap: look "
 "specifically for a diagonal sabai edge across the bodice even when the "
 "sabai fabric matches the dress in color and pattern; if that edge is "
 "ambiguous, sabai_count null, never default to 0. Diagonal-jewelry trap: "
 "a diagonal chain, sash jewelry, or insignia across the bodice is not a "
 "sabai; a sabai is a draped shoulder cloth. Sleeve-length trap: on an "
 "armless mannequin there is no wrist landmark, so if long vs three_quarter "
 "is ambiguous return sleeves ambiguous, never long by default; but report "
 "cuff_position separately: well_below_waist_hip only when cuffs clearly "
 "end substantially below the waist, at or below hip level, not merely just "
 "below the waist; cuffs well below waist/hip may support long sleeves. "
 "Record a shallow round neckline with no standing band as collar round, "
 "and report small cuff slits when visible. A round neck base with a "
 "visible standing collar band is a standing collar. Metallic-brocade trap: "
 "do not require gold color for metallic brocade; it may photograph silver, "
 "grey, or subdued. Report raised_metallic_brocade in textile_closeup only "
 "when a readable close-up shows it; sheen alone does not prove metal "
 "thread. Invisible-construction trap: concealed zippers and absence of a "
 "back slit are not visible features; never report or guess them. A plain "
 "or subdued top, a non-gold hue, sheen, or jewelry do not favour any "
 "style; do not put a style lean in notes. Color is context only. "
 "Features only.")
EXPECTED_KEYS = {"image_type","garment_count","sleeves","collar","sabai_count",
 "shoulder_bare","belt","front_buttons","joined_top_skirt",
 "front_pleats_hanging_panel","beaded_bodice","trousers","waist_sash",
 "cuff_slits","cuff_position","pleated_cloth_beneath_outer_sabai",
 "visible_limits","textile_closeup","colors","notes"}

@app.function(secrets=[modal.Secret.from_name("meta-model-api")], timeout=300)
def verify_model():
    key = os.environ["META_API_KEY"]
    req = urllib.request.Request("https://api.meta.ai/v1/models",
        headers={"Authorization": "Bearer " + key})
    with urllib.request.urlopen(req, timeout=60) as r:
        payload = json.load(r); status = r.status
    ids = [m.get("id") for m in payload.get("data", [])]
    return {"http_status": status, "model_ids": ids, "target_present": MODEL in ids}

@app.function(secrets=[modal.Secret.from_name("meta-model-api")], timeout=1800)
def extract(items):
    key = os.environ["META_API_KEY"]
    out = []
    for nid, b64 in items:
        rec = {"id": nid, "attempts": 0}
        for _ in range(2):
            rec["attempts"] += 1
            body = {"model": MODEL, "max_output_tokens": 16384, "input": [
                {"role": "user", "content": [
                    {"type": "input_text", "text": PROMPT},
                    {"type": "input_image", "image_url": "data:image/jpeg;base64," + b64}]}]}
            req = urllib.request.Request("https://api.meta.ai/v1/responses",
                data=json.dumps(body).encode(), method="POST",
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    payload = json.load(r)
                rec["usage"] = payload.get("usage"); rec["model_returned"] = payload.get("model")
                if "cost" in payload: rec["cost"] = payload["cost"]
                text = "".join(c.get("text", "") for i in payload.get("output", [])
                               if i.get("type") == "message"
                               for c in i.get("content", []) if c.get("type") == "output_text")
                t = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                rec["features"] = json.loads(t[t.index("{"):t.rindex("}")+1]); rec.pop("error", None)
                break
            except urllib.error.HTTPError as e:
                rec["error"] = f"HTTP {e.code}: {e.read()[:300]!r}"
                if e.code in (400, 401, 403, 404, 429): break  # no retry on auth/rate limit
            except Exception as e:
                rec["error"] = f"{type(e).__name__}: {str(e)[:300]}"
        out.append(rec); print(nid, "ok" if "features" in rec else rec.get("error"), rec.get("usage"), flush=True)
    return out

def prep(path):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if max(im.size) > 1024:
        im.thumbnail((1024, 1024))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)  # no EXIF/metadata carried
    return base64.b64encode(b.getvalue()).decode()

@app.local_entrypoint()
def main(limit: int = 0, skip: int = 0, out: str = "retest-post-fix-raw.json", verify: bool = False):
    if verify:
        print(json.dumps(verify_model.remote(), indent=2)); return
    root = Path(__file__).parent
    mapping = json.loads((root/"blind-mapping-local.json").read_text())
    labels = {r["no"]: r for r in json.loads((root/"labels.json").read_text())}
    assert len(mapping) == 38
    items = [(nid, prep(root/labels[no]["path"])) for nid, no in mapping.items()]
    items = items[skip:skip+limit] if limit else items[skip:]
    print("POST-FIX REGRESSION/RETEST (not blind): calling", MODEL, "on", len(items), "neutral items")
    res = [r[0] for r in extract.map([[it] for it in items])]
    (root/out).write_text(json.dumps(res, indent=2, ensure_ascii=False))
    for r in res:
        f = r.get("features") or {}
        print(r["id"], "keys_ok" if set(f) == EXPECTED_KEYS else f"KEYS {sorted(f)}",
              r.get("model_returned"), r.get("error", ""), (r.get("usage") or {}).get("total_tokens"))
