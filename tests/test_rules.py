import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).parents[1]))
from chud_thai_id import identify
import json
from dino_retrieval import exhibit_references, nearest
W={"image_type":"whole_garment","garment_count":1}
def test_all():
    assert identify({**W,"sleeves":"long","sabai_count":1,"belt":True})["style"]=="Siwalai"
    assert identify({**W,"sleeves":"unknown","sabai_count":2})["style"]=="Chakkraphat"
    assert identify({**W,"sabai_count":1,"shoulder_bare":True})["style"]=="Chakri"
    assert identify({**W,"sleeves":"none","sabai_count":0,"beaded_bodice":True})["style"]=="Dusit"
    assert identify({**W,"sleeves":"three_quarter","sabai_count":0})["style"]=="Ruean Ton"
    assert identify({**W,"sleeves":"long","sabai_count":0,"belt":True})["style"]=="Boromphiman"
    r=identify({**W,"sleeves":"long","sabai_count":0,"belt":False})
    assert r["style"] is None and r["candidates"]==["Chitralada","Amarin"]
    assert identify({"image_type":"scrap"})["status"]=="unverifiable"
    assert identify({**W,"sleeves":"long","trousers":True,"waist_sash":True})["style"].endswith("+sash")
    # mislabeled commercial 'Amarin' with sabai/belt can never return Amarin
    assert identify({**W,"sleeves":"long","sabai_count":1,"belt":True})["style"]!="Amarin"
    assert identify({**W,"sleeves":"long","sabai_count":1,"textile_closeup":{"feathered_ikat_edges":True}})["textile"]["type"]=="mudmee"
    r=identify({**W,"sleeves":"three_quarter","sabai_count":0,"textile_closeup":{"raised_metallic_brocade":True}}); assert r["candidates"]==["Ruean Ton","Amarin"]
    rows=json.loads((__import__("pathlib").Path(__file__).parents[1]/"labels.json").read_text())
    assert {r["label_basis"] for r in rows}=={"labelled","inferred","uncertain","not_style"}
    refs=exhibit_references(); assert refs and all(r["evidence_tier"]==1 and r["label_basis"] in ("labelled","inferred") for r in refs)
    fake=[{**refs[0],"embedding":[1,0]},{"evidence_tier":4,"dino_reference_eligible":True,"style":"commercial","embedding":[1,0]}]
    assert len(nearest([1,0],fake,k=5))==1
    q=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/qsmt-chakraphat-2026-12-14.json").read_text())
    assert q["evidence_tier"]==3 and not q["tier_1_exhibit_basis"] and not q["dino_reference_eligible"] and not q["image_included"]
    assert identify(q["rule_input_visible_only"])["style"]==q["predicted_style_pilot_spelling"]=="Chakkraphat" and q["match"]
    s=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/qsmt-siwalai-2026-12-14.json").read_text())
    assert s["evidence_tier"]==3 and not s["tier_1_exhibit_basis"] and not s["dino_reference_eligible"] and not s["image_included"]
    assert identify(s["rule_input_visible_only"])["style"]==s["predicted_style_pilot_spelling"]=="Siwalai" and s["match"]
    assert "NOT caption-confirmed" in s["vision_model_trap"]["interpretation"]
    d=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/qsmt-dusit-2026-12-14.json").read_text())
    assert d["evidence_tier"]==3 and not d["tier_1_exhibit_basis"] and not d["dino_reference_eligible"] and not d["image_included"]
    assert identify(d["rule_input_visible_only"])["style"]==d["predicted_style_pilot_spelling"]=="Dusit" and d["match"]
    # joined is Tier 3 corroboration only: it must not decide Dusit either way
    assert "joined_top_skirt" not in d["rule_input_visible_only"]
    assert identify({**d["rule_input_visible_only"],"joined_top_skirt":False})["style"]=="Dusit"
    tax=json.loads((__import__("pathlib").Path(__file__).parents[1]/"taxonomy.json").read_text())
    assert tax["styles"]["Dusit"]["joined"] is True and "not a deciding rule" in tax["styles"]["Dusit"]["joined_basis"]
    b=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/qsmt-siwalai-balmain-1968-2026-12-14.json").read_text())
    assert b["evidence_tier"]==3 and not b["tier_1_exhibit_basis"] and not b["dino_reference_eligible"] and not b["image_included"]
    assert identify(b["rule_input_visible_only"])["style"]==b["predicted_style_pilot_spelling"]=="Siwalai" and b["match"]
    assert b["caption_only_not_photo_decidable"]["maker_designer"]=="Pierre Balmain"
    # camouflage trap: ambiguous diagonal edge must stay unknown, not become Boromphiman
    assert identify({**b["rule_input_visible_only"],"sabai_count":None})["style"] is None
    c=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/qsmt-chakri-1963-2026-12-14.json").read_text())
    assert c["evidence_tier"]==3 and not c["tier_1_exhibit_basis"] and not c["dino_reference_eligible"] and not c["image_included"]
    assert identify(c["rule_input_visible_only"])["style"]==c["predicted_style_pilot_spelling"]=="Chakri" and c["match"]
    assert c["caption_only_not_photo_decidable"]["date_worn"]=="31 May 1963"
    # 1963 garment is flagged, not used to rewrite the unresolved chronology
    assert "does not by itself prove" in c["date_flag"]["careful_reading"]
    assert "8 styles fixed 1964 vs developed 1964-66" in tax["unresolved"]
    m=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/qsmt-boromphiman-2026-12-14.json").read_text())
    assert m["evidence_tier"]==3 and not m["tier_1_exhibit_basis"] and not m["dino_reference_eligible"] and not m["image_included"]
    assert identify(m["rule_input_visible_only"])["style"]==m["predicted_style_pilot_spelling"]=="Boromphiman" and m["match"]
    assert m["rule_input_visible_only"]["sabai_count"]==0
    # diagonal chain miscounted as sabai would wrongly become Siwalai
    assert identify({**m["rule_input_visible_only"],"sabai_count":1})["style"]=="Siwalai"
    rt=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/qsmt-ruean-ton-2026-12-14.json").read_text())
    assert rt["evidence_tier"]==3 and not rt["tier_1_exhibit_basis"] and not rt["dino_reference_eligible"] and not rt["image_included"]
    # honest lean miss: never counted as a correct identification
    assert rt["match"] is False and "lean miss" in rt["outcome"] and rt["predicted_style_pilot_spelling"] is None
    assert identify(rt["rule_input_visible_only_original"])["candidates"]==["Chitralada","Amarin"]
    r=identify(rt["rule_input_visible_only_corrected_ambiguous"])
    assert r["style"] is None and r["candidates"]==["Ruean Ton","Chitralada","Amarin"]
    assert identify({**rt["rule_input_visible_only_corrected_ambiguous"],"sleeves":"unknown"})["candidates"]==["Ruean Ton","Chitralada","Amarin"]
    assert identify(rt["rule_input_confirmed_features"])["style"]=="Ruean Ton"
    # cuff slits corroborate only: they do not decide an ambiguous case
    assert identify({**rt["rule_input_visible_only_corrected_ambiguous"],"cuff_slits":True})["style"] is None
    assert tax["styles"]["Ruean Ton"]["cuff_slits"] is True and "not a deciding rule" in tax["styles"]["Ruean Ton"]["cuff_slits_basis"]
    rl=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/qsmt-ruean-ton-lotus-2026-12-14.json").read_text())
    assert rl["evidence_tier"]==3 and not rl["tier_1_exhibit_basis"] and not rl["dino_reference_eligible"] and not rl["image_included"]
    assert identify(rl["rule_input_visible_only"])["style"]==rl["predicted_style_pilot_spelling"]=="Ruean Ton" and rl["match"]
    assert "lotus" in rl["caption_only_not_photo_decidable"]["motif"]
    # skirt textiles corroborate only, textile separate: mudmee close-up does not change style, and textile alone cannot identify
    assert identify({**rl["rule_input_visible_only"],"textile_closeup":{"feathered_ikat_edges":True}})["style"]=="Ruean Ton"
    assert identify({**W,"sleeves":"ambiguous","sabai_count":0,"belt":False,"collar":"round","front_buttons":5,"textile_closeup":{"feathered_ikat_edges":True}})["style"] is None
    assert set(tax["styles"]["Ruean Ton"]["skirt_textiles_corroboration"])>={"cotton","mat mii silk (mudmee)","striped silk","chok (jok)"}
    assert "not a deciding rule alone" in tax["styles"]["Ruean Ton"]["skirt_textiles_basis"]
    n=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/nbt-world-amarin-2026-12-14.json").read_text())
    assert n["evidence_tier"]==4 and not n["tier_1_exhibit_basis"] and not n["dino_reference_eligible"] and not n["image_included"]
    assert n["match"] is False and "lean miss" in n["outcome"] and n["predicted_style_pilot_spelling"] is None
    r=identify(n["rule_input_visible_only"]); assert r["style"] is None and r["candidates"]==["Chitralada","Amarin"]
    # silver/grey metallic close-up still does not force Amarin; belt rule unchanged despite Tier 4 optional claim
    assert identify({**n["rule_input_visible_only"],"textile_closeup":{"raised_metallic_brocade":True}})["style"] is None
    assert tax["styles"]["Amarin"]["belt"] is False and any("belt optional" in x["articles"] and "hierarchy stands" in x["action"] for x in tax["conflicts_flagged"])
    g=json.loads((__import__("pathlib").Path(__file__).parents[1]/"references/nbt-world-amarin-diagram-2026-12-14.json").read_text())
    assert g["evidence_tier"]==4 and g["blind_validation"] is False and g["validation_case"] is False
    assert not g["tier_1_exhibit_basis"] and not g["dino_reference_eligible"] and not g["image_included"]
    assert "unchanged: 13 recorded; 8 decide" in g["feature_count"]["after"]
    assert "cuff_zippers" in g["diagram_details"]["construction_notes_not_counted"]
    from chud_thai_id import FEATURES
    # invisible zippers are not schema fields and cannot decide anything if supplied
    assert not any("zipper" in k for k in FEATURES)
    assert identify({**n["rule_input_visible_only"],"cuff_zippers":True,"skirt_side_zipper":True,"back_slit":False})["style"] is None
    assert "NOT identification characteristics" in tax["styles"]["Amarin"]["diagram_corroboration_tier4"]["construction_notes_not_counted"]
    assert tax["styles"]["Amarin"]["belt"] is False
    bl=json.loads((__import__("pathlib").Path(__file__).parents[1]/"validation/nbt-world-amarin-blue-2026-12-14.json").read_text())
    assert bl["evidence_tier"]==4 and not bl["tier_1_exhibit_basis"] and not bl["dino_reference_eligible"] and not bl["image_included"]
    assert bl["match"] is False and "lean miss" in bl["outcome"] and bl["predicted_style_pilot_spelling"] is None
    r=identify(bl["rule_input_visible_only"]); assert r["style"] is None and r["status"]=="uncertain" and r["candidates"]==["Chitralada","Amarin"]
    assert any("uncertain without a lean" in x for x in r["evidence"]) and "lean" not in r
    # plain/subdued/non-gold variants never acquire a style or lean
    for cols in (["blue","silver"],["grey"],["black"],["gold"]):
        rr=identify({**bl["rule_input_visible_only"],"colors":cols}); assert rr["style"] is None and rr["candidates"]==["Chitralada","Amarin"]
    ch=json.loads((__import__("pathlib").Path(__file__).parents[1]/"references/nbt-world-chitralada-diagram-2026-12-14.json").read_text())
    assert ch["evidence_tier"]==4 and ch["blind_validation"] is False and ch["validation_case"] is False
    assert not ch["tier_1_exhibit_basis"] and not ch["dino_reference_eligible"] and not ch["image_included"]
    assert "Essentially identical" in ch["comparison_with_amarin_diagram"]["construction"]
    assert "still not deciding" in ch["corroboration_assessment"]["mudmee_sinh"]
    # Tier 4 fabric options never force the hard pair: mudmee/plain/metallic all uncertain, no lean
    hard={**W,"sleeves":"long","sabai_count":0,"belt":False,"collar":"standing","front_buttons":5}
    for cu in ({"feathered_ikat_edges":True},{"plain_weave":True},{"raised_metallic_brocade":True}):
        rr=identify({**hard,"textile_closeup":cu}); assert rr["style"] is None and rr["candidates"]==["Chitralada","Amarin"] and "lean" not in rr
    assert identify({**hard,"cuff_zippers":True,"skirt_side_zipper":True})["style"] is None
    assert "NOT identification characteristics" in tax["styles"]["Chitralada"]["diagram_corroboration_tier4"]["construction_notes_not_counted"]
    tb=json.loads((__import__("pathlib").Path(__file__).parents[1]/"references/google-ai-phahurat-chitralada-amarin-table-2026-12-14.json").read_text())
    assert tb["evidence_tier"]==4 and tb["blind_validation"] is False and "PHAHURAT" in tb["source"]
    assert "unverified as an exclusive" in tb["verification"]["verdict"]
    gap=tb["phahurat_direct_page_provenance_gap"]; assert "added or sharpened" in gap["gap"] and "fanpage" in gap["credit_line"]
    assert len(gap["page_does_not_say_in_that_comparison"])==3
    # even part-known sinh close-ups and occasion/jewelry claims do not force or lean
    for cu in ({"garment_part":"sinh","raised_metallic_brocade":True,"metal_thread":"silver"},
               {"garment_part":"sinh","feathered_ikat_edges":True,"metal_thread":False},
               {"garment_part":"sinh","plain_weave":True,"metal_thread":False}):
        rr=identify({**hard,"textile_closeup":cu,"notes":"evening royal insignia ornate jewelry"})
        assert rr["style"] is None and rr["candidates"]==["Chitralada","Amarin"] and "lean" not in rr
    from ember_adapter import PROMPT
    assert "contrasting back fall" in PROMPT and "two separately" in PROMPT and "sabai_count to null" in PROMPT
    assert "diagonal sabai edge" in PROMPT and "fabric matches the dress" in PROMPT and "never default to 0" in PROMPT
    assert "diagonal chain" in PROMPT and "insignia" in PROMPT and "not a sabai" in PROMPT
    assert "armless mannequin" in PROMPT and "no wrist landmark" in PROMPT and "never " in PROMPT and "round neckline is evidence toward Ruean Ton" in PROMPT and "cuff_slits" in PROMPT
    assert "do not require" in PROMPT and "gold color for metallic brocade" in PROMPT and "silver, grey" in PROMPT and "sheen alone" in PROMPT
    assert "round neck base with a " in PROMPT and "standing collar band is a standing collar" in PROMPT
    assert "concealed cuff zippers" in PROMPT and "never report or guess " in PROMPT
    assert "No-lean trap" in PROMPT and "plain silk" in PROMPT and "Do not put a " in PROMPT and "style lean in notes" in PROMPT

def test_trap_fixes_dec15():
    # Sabai rebalance: separately edged pleated cloth under embroidered outer
    # = second sabai even if the extractor undercounted it as one / left null.
    for sab in (1, None):
        r=identify({**W,"sleeves":"none","sabai_count":sab,"shoulder_bare":True,
                    "pleated_cloth_beneath_outer_sabai":True})
        assert r["style"]=="Chakkraphat", r
    # Back fall/reverse/lining alone still cannot create a second sabai:
    # field false/null leaves a one-sabai bare-shoulder call alone.
    for v in (False, None):
        assert identify({**W,"sabai_count":1,"shoulder_bare":True,
                         "pleated_cloth_beneath_outer_sabai":v})["style"]=="Chakri"
    # Contradiction stays uncertain, never forced.
    r=identify({**W,"sleeves":"long","sabai_count":0,"belt":True,
                "pleated_cloth_beneath_outer_sabai":True})
    assert r["style"] is None and r["status"]=="uncertain"
    # Camouflaged diagonal edge: sabai null is never treated as 0.
    assert identify({**W,"sleeves":"long","sabai_count":None,"belt":True})["style"] is None
    # Sleeve rebalance: ambiguous + cuffs well below waist/hip may support long.
    r=identify({**W,"sleeves":"ambiguous","cuff_position":"well_below_waist_hip",
                "sabai_count":1,"belt":True})
    assert r["style"]=="Siwalai" and any("well below" in x for x in r["evidence"])
    r=identify({**W,"sleeves":"ambiguous","cuff_position":"well_below_waist_hip",
                "trousers":True,"waist_sash":True})
    assert r["style"].endswith("+sash")
    # Armless caution kept: at/near waist, hidden or unknown cuffs promote nothing.
    for cp in ("at_or_near_waist","above_waist","not_visible","unknown"):
        assert identify({**W,"sleeves":"ambiguous","cuff_position":cp,
                         "sabai_count":1,"belt":True})["style"] is None, cp
    # Explicit three_quarter is never overridden by cuff position.
    assert identify({**W,"sleeves":"three_quarter","cuff_position":"well_below_waist_hip",
                     "sabai_count":0})["style"]=="Ruean Ton"
    # Round collar + cuff slits block the cuff-position shortcut.
    r=identify({**W,"sleeves":"ambiguous","cuff_position":"well_below_waist_hip",
                "sabai_count":0,"belt":False,"collar":"round","front_buttons":5,"cuff_slits":True})
    assert r["style"] is None and "Ruean Ton" in r["candidates"]
    # Cropped garment: bodice construction can give at most probable_cropped,
    # with limits stated; never "identified", never a whole garment.
    C={"image_type":"cropped_garment","garment_count":1,"visible_limits":["hem out of frame"]}
    r=identify({**C,"sleeves":"long","sabai_count":1,"belt":True})
    assert r["style"]=="Siwalai" and r["status"]=="probable_cropped"
    assert r["image_type"]=="cropped_garment" and any("whole garment remains primary" in x for x in r["limits"])
    assert any("not a whole garment" in x for x in r["evidence"])
    # Cropped hard pair stays uncertain with no lean, whatever fabric/hue/jewelry.
    r=identify({**C,"sleeves":"ambiguous","cuff_position":"well_below_waist_hip",
                "sabai_count":0,"belt":False,"collar":"standing","front_buttons":5,
                "colors":["gold"],"notes":"ornate jewelry evening sheen",
                "textile_closeup":{"raised_metallic_brocade":True}})
    assert r["style"] is None and r["candidates"]==["Chitralada","Amarin"] and "lean" not in r
    # Scrap/close-up alone still unverifiable even with deciding-looking features.
    for t in ("scrap","closeup","detail"):
        r=identify({"image_type":t,"garment_count":1,"sabai_count":2,
                    "pleated_cloth_beneath_outer_sabai":True,"sleeves":"long"})
        assert r["style"] is None and r["status"]=="unverifiable", t
    # Whole-garment hard pair unchanged by the new fields.
    r=identify({**W,"sleeves":"ambiguous","cuff_position":"well_below_waist_hip",
                "sabai_count":0,"belt":False,"collar":"standing","colors":["blue"]})
    assert r["style"] is None and r["candidates"]==["Chitralada","Amarin"] and "lean" not in r
    from ember_adapter import PROMPT
    assert "cropped_garment" in PROMPT and "a crop is not a whole garment" in PROMPT
    assert "IS a second" in PROMPT and "even if it also falls at the back" in PROMPT
    assert "lining alone" in PROMPT and "well_below_waist_hip" in PROMPT
    assert "may support long" in PROMPT and "never default to 0" in PROMPT
    assert "diagonal chain" in PROMPT and "concealed cuff zippers" in PROMPT


def test_combined_panel_dec15():
    from combined_panel import panel, as_text
    hard={**W,"sleeves":"long","sabai_count":0,"belt":False,"collar":"standing","front_buttons":5}
    # Saved neighbours for the labelled Amarin row are Chitralada-first;
    # the panel must still stay uncertain, no lean, caveat printed.
    p=panel(hard,no=9)
    assert p["decision"]["style"] is None and p["decision"]["candidates"]==["Chitralada","Amarin"]
    assert "lean" not in p["decision"] and p["dino_evidence"]["available"]
    assert any("stays uncertain without a lean" in x for x in p["flags"])
    assert "same-exhibit" in as_text(p) and p["human_verify"]
    # Even unanimous supplied neighbours cannot force the hard pair.
    nb=[{"no":1,"style":"Amarin","label_basis":"labelled","cosine":0.99,"same_ensemble":False}]*3
    assert panel(hard,neighbours=nb)["decision"]["style"] is None
    # Disagreement is flagged, rules unchanged.
    p=panel({**W,"sleeves":"long","sabai_count":1},neighbours=nb)
    assert p["decision"]["style"]=="Siwalai" and any("disagreement" in x for x in p["flags"])
    # New photo: no saved neighbours, said plainly, nothing faked.
    p=panel({**W,"sleeves":"long","sabai_count":1})
    assert not p["dino_evidence"]["available"] and "fresh" in p["dino_evidence"]["source"]

if __name__=="__main__": test_all(); test_trap_fixes_dec15(); test_combined_panel_dec15(); print("all rule tests passed (incl. Dec 15 trap fixes)")
