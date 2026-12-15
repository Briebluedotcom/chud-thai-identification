#!/usr/bin/env python3
"""Chud Thai ID pilot: VLM feature checklist -> deterministic rules.

The vision model is asked only what is visible, never to name the style.
Offline mode accepts that checklist as JSON, which is the tested path.

Provenance (Ed, Dec 14): rules are based first on Ed's owned exhibit garments
and labels (Tier 1, labels.json), then exhibit QR sheets read (Tier 2), then
reliable Thai articles for gaps (Tier 3), then English secondary (Tier 4).
Commercial images are rejects/comparison only. Article conflicts with labelled
exhibit garments are flagged in taxonomy.json, not silently overridden.
"""
import argparse, json, sys
from pathlib import Path

FEATURES = {
 "image_type":"unknown", "garment_count":None, "sleeves":"unknown",
 "collar":"unknown", "sabai_count":None, "shoulder_bare":None,
 "belt":None, "front_buttons":None, "joined_top_skirt":None,
 "front_pleats_hanging_panel":None, "beaded_bodice":None,
 "trousers":None, "waist_sash":None, "cuff_slits":None, "visible_label":None,
 # Dec 15 post-blind-test trap-fix fields (generic, visible only):
 # cuff_position: above_waist/at_or_near_waist/well_below_waist_hip/
 # not_visible/unknown. pleated_cloth_beneath_outer_sabai is True only for a
 # separately edged pleated cloth under an embroidered outer shoulder cloth,
 # never for a back fall/reverse/lining alone.
 "cuff_position":"unknown", "pleated_cloth_beneath_outer_sabai":None,
 "visible_limits":[], "textile_closeup":{}, "colors":[], "notes":""}

def result(style, status, why, f, candidates=None):
    cropped = f.get("image_type") == "cropped_garment"
    why = list(why) + list(f.get("_derived_notes") or [])
    limits = list(f.get("visible_limits") or [])
    if cropped:
        # A crop is never passed off as a whole garment: bodice construction
        # can support at most a probable call, with the limits stated.
        if status in ("identified", "probable"):
            status = "probable_cropped"
        limits.append("cropped garment: hem/lower construction out of frame; "
                      "whole garment remains primary, human must verify")
        why.append("cropped garment, not a whole garment")
    return {"style":style,"candidates":candidates or ([style] if style else []),
            "status":status,"evidence":why,"image_type":f.get("image_type"),
            "limits":limits,"textile":textile(f),
            "color_context":{"colors":f.get("colors",[]),
            "note":"context only, never a style identifier"},
            "visible_label_reported_separately":f.get("visible_label"),
            "evidence_basis":"Tier 1 Ed exhibit; see taxonomy.json evidence_hierarchy","human_verify":True}

def textile(f):
    c=f.get("textile_closeup") or {}
    if not c: return {"type":"unknown","why":"no readable close-up supplied"}
    if c.get("feathered_ikat_edges"): return {"type":"mudmee","why":"feathered ikat edges"}
    if c.get("phrae_wa_pattern"): return {"type":"phrae_wa","why":"close-up feature supplied"}
    if c.get("discontinuous_hand_picked"): return {"type":"jok","why":"discontinuous hand-picked weft"}
    if c.get("continuous_supplementary_weft"): return {"type":"khit","why":"continuous supplementary weft"}
    if c.get("raised_metallic_brocade"): return {"type":"yok","why":"raised metallic brocade"}
    if c.get("plain_weave"): return {"type":"plain","why":"plain weave close-up"}
    return {"type":"unknown","why":"close-up features inconclusive"}

def identify(raw, use_visible_label=False):
    f={**FEATURES, **raw}
    f["_derived_notes"]=[]  # never accept derived notes from input
    if f["image_type"] in ("scrap","detail","closeup"):
        return result(None,"unverifiable",["not a whole garment; close-up can support weave only"],f)
    if f["image_type"] in ("placard","screenshot"):
        return result(None,"not_a_garment_photo",["label/screenshot is evidence, not a garment identification"],f)
    if (f["garment_count"] or 1) > 1 or f["image_type"]=="group":
        return result(None,"uncertain",["multiple/obscured garments; supply one whole garment"],f)
    if f["image_type"] not in ("whole_garment", "cropped_garment"):
        return result(None,"uncertain",
            ["image_type must be whole_garment (primary) or cropped_garment "
             "(bodice visible, explicit limits); scrap/close-up alone is unverifiable"],f)
    if use_visible_label and f.get("visible_label"):
        return result(f["visible_label"],"label_assisted",["legible label explicitly enabled"],f)
    s, sab, belt = f["sleeves"], f["sabai_count"], f["belt"]
    # Sabai rebalance (Dec 15, generic): a separately edged pleated cloth
    # beneath an embroidered outer shoulder cloth is a second sabai even if
    # it also falls at the back. A back fall/reverse/lining alone never sets
    # that field, so it still cannot create a second sabai here.
    if f.get("pleated_cloth_beneath_outer_sabai") is True:
        if sab == 0:
            return result(None,"uncertain",
                ["contradictory sabai features: pleated cloth beneath an outer "
                 "shoulder cloth reported with sabai_count 0"],f)
        if sab is None or sab < 2:
            sab = 2
            f["_derived_notes"].append(
                "pleated contrasting cloth beneath embroidered outer shoulder "
                "cloth counts as the second sabai, even if it falls at the back")
    # Sleeve rebalance (Dec 15, generic): the armless-mannequin caution stays,
    # but cuffs clearly well below waist/hip may support long sleeves when
    # length was left ambiguous. At/near waist, hidden, or unclear cuffs do
    # not promote anything, and round collar + cuff slits block the shortcut.
    if s in ("ambiguous", "unknown", None) and \
            f.get("cuff_position") == "well_below_waist_hip" and \
            not (f.get("cuff_slits") and "round" in str(f["collar"]).lower()):
        s = "long"
        f["_derived_notes"].append(
            "cuffs well below waist/hip support long sleeves on a display form")
    if f["trousers"]:
        if s=="short": return result("Suea Phra Ratchathan short-sleeve","identified",["trousers","short sleeves"],f)
        if s=="long" and f["waist_sash"]: return result("Suea Phra Ratchathan long-sleeve+sash","identified",["trousers","long sleeves","waist sash"],f)
        if s=="long": return result("Suea Phra Ratchathan long-sleeve","identified",["trousers","long sleeves","no sash reported"],f)
        return result(None,"uncertain",["menswear indicated; sleeve length missing"],f)
    if sab is not None and sab>=2:
        return result("Chakkraphat","identified",["two sabai layers"],f)
    if sab==1 and s=="long":
        return result("Siwalai","identified",["long sleeves","one sabai"],f)
    if sab==1 and f["shoulder_bare"]:
        return result("Chakri","identified",["one sabai","one shoulder bare"],f)
    if s=="none" and sab==0:
        return result("Dusit","identified" if f["beaded_bodice"] else "probable",
                      ["sleeveless","no sabai"]+(["beaded bodice"] if f["beaded_bodice"] else []),f)
    if s=="three_quarter" and sab==0:
        if (f.get("textile_closeup") or {}).get("raised_metallic_brocade"):
            return result(None,"uncertain",["three-quarter sleeves","metallic brocade","ICH Thai allows an older-wearer Amarin variant"],f,["Ruean Ton","Amarin"])
        return result("Ruean Ton","identified",["three-quarter sleeves","no sabai"]+(["cuff slits (Tier 3 corroboration)"] if f.get("cuff_slits") else []),f)
    if s=="long" and sab==0 and belt is True:
        return result("Boromphiman","identified",["long sleeves","no sabai","belt"],f)
    if s=="long" and sab==0 and belt is False:
        return result(None,"uncertain",
          ["long sleeves, no sabai, no belt","fabric richness alone does not settle Chitralada vs Amarin","uncertain without a lean: plain/subdued top or non-gold hue is not a Chitralada lean; need readable sinh close-up or reliable context"],
          f,["Chitralada","Amarin"])
    if s=="long" and sab==0:
        return result(None,"uncertain",["belt/buttons/joined construction not visible"],f,
                      ["Chitralada","Amarin","Boromphiman"])
    if s in ("unknown","ambiguous",None) and sab==0 and belt is False and (
            f["front_buttons"]==5 or "round" in str(f["collar"]).lower()):
        # QSMT Ruean Ton lean miss, Dec 14: on an armless mannequin there is
        # no wrist landmark, so ambiguous sleeve length must not drop
        # Ruean Ton. Round neckline / five buttons / cuff slits corroborate
        # it; none of them decides alone.
        why=["sleeve length ambiguous","no sabai","no belt"]
        if f["front_buttons"]==5: why.append("five front buttons")
        if "round" in str(f["collar"]).lower(): why.append("round neckline, evidence toward Ruean Ton")
        if f.get("cuff_slits"): why.append("cuff slits (Tier 3 corroboration)")
        return result(None,"uncertain",why,f,["Ruean Ton","Chitralada","Amarin"])
    return result(None,"uncertain",["construction checklist incomplete or contradictory"],f)

def main():
    p=argparse.ArgumentParser(); p.add_argument("features_json")
    p.add_argument("--use-visible-label",action="store_true"); a=p.parse_args()
    data=json.loads(Path(a.features_json).read_text())
    print(json.dumps(identify(data,a.use_visible_label),indent=2,ensure_ascii=False))
if __name__=="__main__": main()
