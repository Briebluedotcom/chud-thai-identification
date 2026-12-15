#!/usr/bin/env python3
"""Blind Ember feature extraction via Modal (secret meta-model-api).

Blind protocol (Dec 14 2026, pre-batch): the remote function receives only
neutral IDs, one generic prompt, and image bytes. No style label, label
basis, evidence, filename/path, caption, or per-photo hint crosses. The
prompt is the ember_adapter prompt sanitized for blindness: style names
removed from traps, visible_label dropped, and the model told to ignore all
text/signage/cards in the photo. One generic framing rule added: assess the
single principal complete garment; two equally prominent = group.
Labels stay local and are joined only at scoring time.

Run: modal run blind_test_modal.py --limit 1
"""
import base64, io, json, os, random, urllib.request, urllib.error
from pathlib import Path
import modal

app = modal.App("chud-thai-blind-test")
MODEL = "muse-ember-1.0"
PROMPT = (
 "Inspect this garment photo. Do NOT name or guess any dress style. Ignore "
 "all text, signage, cards, placards and labels in the image completely; "
 "never transcribe them. Assess the single principal complete garment in "
 "the centre/foreground; background partial garments do not count. If two "
 "or more complete garments are equally prominent, image_type is group. "
 "Return ONLY a JSON object, no markdown, with exactly these keys: "
 "image_type (whole_garment/closeup/scrap/placard/group/unknown), "
 "garment_count (integer), sleeves (none/short/three_quarter/long/unknown/ambiguous), "
 "collar (round/standing/strapless/other/unknown), sabai_count (integer or null), "
 "shoulder_bare (true/false/null), belt (true/false/null), "
 "front_buttons (integer or null), joined_top_skirt (true/false/null), "
 "front_pleats_hanging_panel (true/false/null), beaded_bodice (true/false/null), "
 "trousers (true/false/null), waist_sash (true/false/null), cuff_slits (true/false/null), "
 "textile_closeup (object, {} unless a readable weave close-up is present), "
 "colors (array of strings), notes (string). "
 "Use null when not visible. Never guess material, region, age, or "
 "construction hidden from camera. Sabai-count trap: do not count a "
 "contrasting back fall, reverse side, or possible lining of a single "
 "shoulder cloth as a second sabai. Count two only when two separately "
 "draped shoulder cloths are visible, such as a pleated inner cloth beneath "
 "an embroidered outer one; if ambiguous, sabai_count null and explain in "
 "notes. Camouflaged-sabai trap: look specifically for a diagonal sabai "
 "edge across the bodice even when the sabai fabric matches the dress in "
 "color and pattern; if that edge is ambiguous, sabai_count null, never "
 "default to 0. Diagonal-jewelry trap: a diagonal chain, sash jewelry, or "
 "insignia across the bodice is not a sabai; a sabai is a draped shoulder "
 "cloth. Sleeve-length trap: on an armless mannequin there is no wrist "
 "landmark, so if long vs three_quarter is ambiguous return sleeves "
 "ambiguous, never long by default; use cuff position against waist/hip "
 "only cautiously. Record a shallow round neckline with no standing band "
 "as collar round, and report small cuff slits when visible. A round neck "
 "base with a visible standing collar band is a standing collar. "
 "Metallic-brocade trap: do not require gold color for metallic brocade; "
 "it may photograph silver, grey, or subdued. Report raised_metallic_brocade "
 "in textile_closeup only when a readable close-up shows it; sheen alone in "
 "a whole-garment photo does not prove metal thread. Invisible-construction "
 "trap: concealed zippers and absence of a back slit are not visible "
 "features; never report or guess them. A plain or subdued top and a "
 "non-gold hue do not favour any style; do not put a style lean in notes. "
 "Color is context only. Features only.")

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
                text = "".join(c.get("text", "") for i in payload.get("output", [])
                               if i.get("type") == "message"
                               for c in i.get("content", []) if c.get("type") == "output_text")
                t = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                rec["features"] = json.loads(t[t.index("{"):t.rindex("}")+1]); rec.pop("error", None)
                break
            except urllib.error.HTTPError as e:
                rec["error"] = f"HTTP {e.code}: {e.read()[:300]!r}"
                if e.code in (400, 401, 403, 404): break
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
def main(limit: int = 0, skip: int = 0, out: str = "blind-raw.json"):
    root = Path(__file__).parent
    rows = [r for r in json.loads((root/"labels.json").read_text())
            if r["category"] in ("style", "mens", "uncertain")]
    random.Random(20261214).shuffle(rows)
    mapping = {f"item-{i+1:03d}": r["no"] for i, r in enumerate(rows)}
    (root/"blind-mapping-local.json").write_text(json.dumps(mapping, indent=2))
    items = [(nid, prep(root/r["path"])) for nid, r in zip(mapping, rows)]
    items = items[skip:skip+limit] if limit else items[skip:]
    print("calling Ember on", len(items), "neutral items")
    # One image per Modal input: a 37-image single input hung in blob upload
    # (0 tasks, Dec 14) per known Modal blob lesson. Same prompt/protocol.
    res = [r[0] for r in extract.map([[it] for it in items])]
    (root/out).write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(json.dumps(res, indent=2, ensure_ascii=False)[:3000])
