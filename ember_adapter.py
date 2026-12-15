#!/usr/bin/env python3
"""Ember feature-extraction adapter, following Brieblue Buying Agent patterns.

No key is read from files. Run only where META_API_KEY is set in the environment and
api.meta.ai is reachable (or port call_ember() into the existing Modal
workaround, using its secret there). The model returns visible features
only -- chud_thai_id.identify() makes the decision.
"""
import base64, io, json, os, urllib.request
MODEL="muse-ember-1.0"; URL="https://api.meta.ai/v1/responses"
PROMPT=("Inspect this garment photo. Do NOT name a Thai dress style. Return only "
"JSON visible features: image_type (whole_garment/cropped_garment/closeup/scrap/placard/group/unknown), "
"garment_count, sleeves (none/short/three_quarter/long/unknown/ambiguous), collar, sabai_count, "
"shoulder_bare, belt, front_buttons, joined_top_skirt, front_pleats_hanging_panel, "
"beaded_bodice, trousers, waist_sash, cuff_slits, visible_label (exact legible text or null), "
"cuff_position (above_waist/at_or_near_waist/well_below_waist_hip/not_visible/unknown), "
"pleated_cloth_beneath_outer_sabai (true/false/null), visible_limits (array), "
"textile_closeup object, colors, notes. Use null when not visible. Never guess "
"material, region, age, or construction hidden from camera. Image-type rule: "
"whole_garment only when essentially the full garment including hem is in frame; "
"cropped_garment when one garment bodice/torso and waist area are visible but "
"hem or lower construction is out of frame (list what is missing in "
"visible_limits; a crop is not a whole garment); closeup/scrap when only "
"fabric or a detail shows, with no bodice construction. Sabai-count trap: "
"do not count a contrasting back fall, reverse side, or possible lining of a "
"single saphak as a second sabai. Count two sabai only when two separately "
"draped shoulder cloths are visible. Rebalance: a pleated contrasting cloth "
"with its own edge and drape beneath an embroidered outer saphak IS a second "
"sabai even if it also falls at the back - set "
"pleated_cloth_beneath_outer_sabai true and count two; a back fall, reverse, "
"or lining alone, with no separately edged pleated cloth under the outer "
"cloth at shoulder or bodice, is not. Count two for two separately draped "
"shoulder cloths, such as a pleated inner cloth beneath an "
"embroidered outer saphak; if this is ambiguous, set sabai_count to null and "
"explain the ambiguity in notes. Camouflaged-sabai trap: look specifically "
"for a diagonal sabai edge across the bodice even when the sabai fabric "
"matches the dress in color and pattern; a matching-fabric sabai is still a "
"sabai. If that edge is ambiguous, set sabai_count to null and note it, "
"never default to 0. Diagonal-jewelry trap: a diagonal chain, sash "
"jewelry, or insignia across the bodice is not a sabai; a sabai is a "
"draped shoulder cloth. Do not count jewelry in sabai_count. Sleeve-length "
"trap: on an armless mannequin there is no wrist landmark, so if long vs "
"three_quarter is ambiguous return sleeves ambiguous (or unknown), never "
"long by default. Use cuff position against waist/hip only cautiously and "
"note it, but report cuff_position separately: well_below_waist_hip only when "
"cuffs clearly end substantially below the waist, at or below hip level, not "
"merely just below the waist; cuffs well below waist/hip may support long "
"sleeves. Mannequin proportions and a cropped jacket can make three-quarter "
"sleeves look long. A round neckline is evidence toward Ruean Ton, so "
"record collar as round rather than upgrading it to a standing collar, "
"and report small cuff slits when visible. Metallic-brocade trap: do not require "
"gold color for metallic brocade; it may photograph silver, grey, or subdued. "
"Report raised_metallic_brocade in textile_closeup only when a readable "
"close-up shows it, whatever the hue; sheen alone in a whole-garment photo "
"does not prove metal thread, so leave it unset and note the ambiguity. "
"Collar wording trap: a round neckline is evidence toward Ruean Ton only "
"when it is shallow round with no standing band; a round neck base with a "
"visible standing collar band is a standing collar, so report collar standing. "
"Invisible-construction trap: concealed cuff zippers, skirt side zippers, "
"and absence of a back slit are not visible features; never report or guess "
"them from a whole-garment photo. "
"No-lean trap: a plain or subdued top and a non-gold hue do not favour any "
"style; an Amarin top can be plain silk, and the sinh metal brocade or "
"occasion is often unprovable from a whole-garment photo. Do not put a "
"style lean in notes; report only visible features and ambiguity. "
"Color is context only. Still return features only.")
def image_data_url(path):
    raw=open(path,"rb").read()
    try:
        from PIL import Image
        im=Image.open(io.BytesIO(raw))
        if im.width>1024:
            im=im.resize((1024,round(im.height*1024/im.width))); b=io.BytesIO()
            im.convert("RGB").save(b,"JPEG",quality=88); raw=b.getvalue()
    except Exception: pass
    return "data:image/jpeg;base64,"+base64.b64encode(raw).decode()
def call_ember(path):
    key=os.environ.get("META_API_KEY")
    if not key: raise RuntimeError("META_API_KEY not set; use offline feature JSON")
    body={"model":MODEL,"max_output_tokens":16384,"input":[{"role":"user","content":[
        {"type":"input_text","text":PROMPT},
        {"type":"input_image","image_url":image_data_url(path)}]}]}
    req=urllib.request.Request(URL,data=json.dumps(body).encode(),method="POST",
        headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    with urllib.request.urlopen(req,timeout=600) as r: payload=json.load(r)
    text="".join(c.get("text","") for i in payload.get("output",[]) if i.get("type")=="message"
                 for c in i.get("content",[]) if c.get("type")=="output_text")
    return json.loads(text.strip().removeprefix("```json").removesuffix("```"))
