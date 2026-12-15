# Chud Thai identification pilot — STATUS (Dec 15, 2026)

Public research status, audited Dec 15, 2026. Photographs, unsent correspondence, contact details, and local paths are not included in this repository.

## Ed's intent, priority, rules (his decisions)
- A Chud Thai identification app: photo → identification across types,
  regions, materials; Hill Tribe pieces added in Chiang Mai. Started Dec 14
  from material already collected.
- Basis rule, his words: "Display exhibit should be basis of the
  identification. Since this is real world and owned. Then reliable
  articles etc."
- Whole garment, not scraps/close-ups (his Nov 27 field test: full-piece
  15/15, close-ups 2/4). Search in Thai when English is thin ("May need to
  search in Thai"). Originals sacred, never edited/duplicated.
- Not Ed's decisions (Muse proposals/opinions, unjudged by him): regional/
  Hill Tribe as separate branches; agent-rules-first/DINO-second design;
  "cookie significance" read as color (unconfirmed); "DINO evidence plus
  rules is the app, neither alone" (Dec 14 read); trap-fix list; GitHub
  later.

## Exhibit, UNESCO, taxonomy
- CHUDTHAI: SACIT Craftsmanship — Timeless Elegance, Dec 11–17, 2026, Art
  Jewel 5F Siam Paragon, 30+ ensembles, all eight royal women's styles,
  artisan demos, NIMBUS. Ed photographed it Dec 13.
- UNESCO: "Chud Thai: knowledge, craftsmanship and practices of the Thai
  national costume", element/file 02321/2321, Representative List 2026
  (21.COM). Dec 2/Xiamen/Decision 21.COM 7.b.27 rest on news: nomination
  form hit human verification and was NOT read; adopted decision text not
  retrieved; element page itself lists no 8+3. Sources:
  research notes summarized here (Leventon & Gluckman
  *In Royal Fashion*, QSMT 2013, is top print source; 2023 construction
  study; Conway; Thepboriruk; Peleggi).
- 11 official: women's Ruean Ton (casual, round neck, 3/4 sleeves, 5
  buttons, cuff slits), Chitralada (daytime formal, long sleeves, ~2.5 cm
  standing collar), Amarin (same cut, gold brocade, evening, no belt per
  exhibit), Boromphiman (one sewn dress, front pleats/chai phok, belt),
  Dusit (sleeveless beaded, belt, front pleats), Chakri (one sabai, bare
  shoulder), Siwalai (long sleeves + embroidered sabai, no inner pleated
  shawl), Chakkraphat/Chakraphat (two layered sabai, most ornate); men's
  Suea Phra Ratchathan short-sleeve / long-sleeve / long-sleeve+waist sash
  (collar 3.5–4 cm, 5 buttons, sash tied left).
- Stubs only: Lanna, Isan, Central, Southern, historical; Hill Tribe
  Karen/Hmong/Mien/Lahu/Lisu/Akha/Lua/Tin/Khmu/Mlabri.

## Photos, labels, QR sheets (exact)
- 75 images + 1 video (manifest nos. 1–76; #3 is a gold Hello Kitty tree
  video, not evidence). Original photographs are not included; labels use placeholder paths.
- Outfits: Ruean Ton 2, Chitralada 2, Amarin 1, Boromphiman 4, Dusit 3,
  Chakri 3, Siwalai 7, Chakkraphat 5, men's 5 (short 1, long 1, sash 3) =
  32 eligible; placards/QR cards 6, screenshots 7, details 24, uncertain 6
  (#13/#15/#16/#22/#23 Chitralada-vs-Amarin, #44 mixed group), NIMBUS 0.
- labels.json: 24 labelled rows (13 cards/screenshots + 11 same-ensemble
  garments), 21 inferred garments, 6 uncertain, 24 not_style. #7 Dusit is
  inferred, conservatively. Caveat found by blind test: the "32 whole
  garments" include 7 torso/mid-skirt crops (#11/#28/#37/#48/#61/#65/#73).
- QRs: 9/11 close QRs decoded; both Dusit QRs (#6) unreadable, no URL
  guessed. English Drive sheets read in live-browser preview Dec 14 (no
  local copies): Chakri, Amarin, Boromphiman, Siwalai; Thai folders opened,
  not translated; #69 = Siwalai Thai folder. Legible: Siwalai placard #69,
  Ruean Ton Thai screenshot #56, Boromphiman English #72; Chakkraphat #38
  partly. No makers/workshops/regions/prices in legible text. English+Thai
  web search found no actual sheets online.
- Still missing: Dusit sheets/QR URLs, Chitralada sheet body (#53 blurry),
  Chakkraphat Thai body (#49) + fine English (#38), readable Siwalai Thai
  body (#33), Ruean Ton original file (#56 legible), Dusit #62 body.
  Recovery would require the exhibit organizer or a museum/library source.

## Hierarchy and guardrails
1. Tier 1: Ed's owned exhibit photos/labels (DINO references + rule
   examples). 2. Tier 2: exhibit QR sheets actually read, paraphrased.
3. Tier 3: Thai primary/scholarly/museum (QSMT here). 4. Tier 4: English
   secondary (NBT, Google/PHAHURAT). Commercial images: comparison/rejects
   only, never training/reference. Articles never silently override labelled
   garments; conflicts flagged. Uncertain stays uncertain, NO lean. Human
   verifies every identification. No SACIT/QSMT/NBT images in this folder.
   Vision model reports visible features only, never names the style;
   deterministic rules decide. Scrap alone unverifiable; close-up = weave.

## Code and how to run
    python3 chud_thai_id.py examples/siwalai.json
    python3 tests/test_rules.py            # passes Dec 15
    python3 evaluate.py --from-evidence    # sanity only
    python3 dino_retrieval.py              # local readiness (deps absent)
    python3 combined_panel.py examples/chitralada-vs-amarin.json --no 9 --text
Files: chud_thai_id.py (rules), taxonomy.json, labels.json, ember_adapter.py
(prompt/schema; live calls ran via Modal scripts), dino_retrieval.py, evaluate.py, blind_test_modal.py,
blind_test_ember_1-1_modal.py, score_blind.py, dino_loo_modal.py,
retest_post_fix_modal.py, score_retest.py, combined_panel.py (Dec 15),
examples/, validation/ (10), references/ (3), reports + result JSONs,
thai-audit-2026-12-14.md, chitralada-vs-amarin.md.
Evidence sanity: 38 rows, 27 decided matching labels, 11 uncertain — rule
consistency, NOT photo accuracy.

## Characteristics, textile, color
- 13 recorded (12 first count + cuff slits). 8 decide in code: sleeves,
  sabai count, bare shoulder, belt, beaded bodice, trousers, waist sash,
  metallic-brocade fabric (only to keep 3/4-sleeve Ruean Ton/older Amarin
  uncertain). Corroboration: collar, front buttons, joined/separate, front
  pleats/hanging panel, cuff slits. Invisible zippers/back-slit absence are
  construction notes, not features.
- Textile separate layer: yok brocade (not always supplementary weft in
  Thai usage), mudmee/mat mi (Isan weft ikat, feathered), khit (continuous
  supplementary weft), jok/chok (discontinuous hand-picked), phrae wa
  (Phu Tai Kalasin, khit+jok), plain. Ruean Ton sinh corroboration: cotton,
  mat mii, striped silk, chok, embroidered hem. Textile never decides alone.
- Color: day/royal/mourning context only, never a style identifier
  (Wednesday-night grey/dark-purple variant noted).

## Thai audit (Dec 14) — changed / held / unresolved
Changed: Amarin older-wearer variant (wide round collar, 3/4 sleeves;
metallic+3/4 = Ruean Ton/Amarin uncertain); Boromphiman opens back OR front;
Dusit belt/front pleats/chai phok; collar measures; phrae wa = khit+jok;
yok caveat. Held: 8+3, sabai counts, mudmee/khit/jok, day colors, national
inventory 2023, cabinet 26 Mar 2024, exhibit facts. Unresolved: Siwalai
collar (exhibit #65/#68 standing vs ICH round — collar not deciding) and
hall-vs-garden naming; Chitralada ICH button count; men's 1979 vs 1980;
eight styles 1964 vs 1964–66 (1963 Chakri wearing flagged, chronology
unchanged); missing SACIT sheets.

## Chitralada vs Amarin — the hard pair
Same cut (~2.5 cm standing collar, long sleeves, separate blouse/sinh, no
sabai/slit); difference is fabric/occasion/jewelry. NBT diagrams (Tier 4)
essentially identical; plain top + brocade sinh overlaps both. Mudmee sinh
= strongest Chitralada corroboration, plain weak, brocade top at most
corroboration — none decides. Confirmed Amarin photographs silver-grey and
blue; plain/subdued/non-gold is not Chitralada evidence. NBT "belt optional"
conflicts Tier 2 no-belt; exhibit stands.
Ed's clean table (Chitralada without metallic vs Amarin gold/silver) is a
Google AI summary citing PHAHURAT's commercial guide. PHAHURAT itself says
only Amarinนิยม gold-mixed yok/yok din thong, Chitralada plain bordered or
all-over yok — no without-metallic, silver/yok ngoen, or matmi; fanpage
credit. ICH (Tier 3): no metallic exclusion, no silver skirt. PRD: Amarin
yok dok OR gold brocade. Explicit QSMT wording secondary only. So code
stays uncertain without a lean, even with sinh close-ups, until a Tier 1/2/3
primary exclusion exists. No primary answer is on file. Commercial sabai/belt "Amarin" = mislabelled rejects.

## External validations (Muse read features + rules; NOT Ember/DINO)
QSMT Tier 3, 8, captions after prediction, no images copied:
1 Chakkraphat correct (two sabai). 2 Siwalai correct (blue back fall trap).
3 Dusit correct (one-piece caption-only corroboration). 4 Siwalai Balmain
1968 correct (camouflaged sabai trap: ambiguous = null, never 0).
5 Chakri 1963 correct (Japan, 31 May 1963, caption-only). 6 Boromphiman
correct (diagonal chain ≠ sabai). 7 Ruean Ton **lean miss** (uncertain
leaning Chitralada; armless mannequin sleeves overcalled long; trap+rule
fixed, cuff slits added). 8 Ruean Ton lotus correct.
NBT Tier 4: silver-grey Amarin **lean miss**, blue Amarin **lean miss**
(Ed: "All amarin") → no-lean rule. Labelled Amarin/Chitralada diagrams =
references only, not validation. No QSMT Chitralada/Amarin tested.

## Blind tests and DINO (exact; rules frozen, no tuning on test)
Protocol (both Ember runs): Modal secret route, 38 photos (32 scored + 6
uncertain descriptive), neutral shuffled IDs, generic prompt/schema, style
names removed, signage ignored, no labels/paths/EXIF, 1024px transit,
smoke first. Cost not returned by API.
- **Ember 1.0:** 39 calls, 282,046 tokens. Decided 16: **12 correct, 4
  wrong**; 16 undecided (9 uncertain, 7 crops); candidates include true
  14/32. Labelled 11: 2 decided, both correct. Inferred 21: 10/4/7. Men's
  5/5, Ruean Ton 2/2. Both Chitralada uncertain pair; Amarin #9 uncertain
  empty. All 4 wrong = Chakkraphat one-sabai → Chakri (back-fall trap
  overcorrected; two sabai never reported). Sleeve trap overcorrected;
  Dusit #7 sabai null; buttons often 4 not 5.
- **Ember 1.1** (exact ID verified from models list; byte-identical prompt;
  trap fixes NOT applied): 41 calls, 338,391 tokens (+20%). Decided 14:
  **12 correct, 2 wrong**; 18 undecided (12 uncertain, 6 crops); candidates
  14/32. Labelled: 3 decided, all correct. Two sabai once (#39); both wrong
  still Chakkraphat undercounts (#40→Chakri, #36→Siwalai). Ambiguous sleeves
  worse 16/38 vs 14/38 (men's sash lost). Safer, more conservative.
- **DINOv2-large LOO** (`facebook/dinov2-large`, Modal T4; DINOv3 approved
  Dec 2 but no HF token/secret on Modal): 32 Tier 1 rows, grey-pad square,
  CLS cosine. **Top-1 21/32 (65.6%), top-3 26/32 (81.3%)**; possible-only
  21/29, 26/29. Labelled 7/11, 10/11; inferred 14/21, 16/21; crops 6/7, 7/7;
  whole 15/25, 19/25. Chakkraphat 5/5, Chakri 3/3, Siwalai 6/7,
  Boromphiman 2/4+4/4, Dusit 1/3, Ruean Ton 0/2. 11 same-ensemble groups,
  9/32 nearest same ensemble; **ensemble-excluded 16/32, 20/32; possible
  16/22 (72.7%), 20/22 (90.9%)**. Amarin #9 nearest Chitralada #47 (0.9479)
  — hard pair not separated. Same exhibit/mannequins/backgrounds/inferred
  labels flatter it: retrieval evidence, not classifier or field accuracy.

## Dec 15 post-fix: trap fixes, regression/retest, DINO panel
Generic fixes only, no per-photo tuning/overrides:
(1) `pleated_cloth_beneath_outer_sabai` — separately edged pleated cloth
under an embroidered outer shoulder cloth = second sabai even if it falls at
the back; back fall/reverse/lining alone still is not; camouflaged edge null
never 0; chain/insignia not a sabai; field-true + sabai 0 = uncertain.
(2) `cuff_position` — armless caution kept, cuffs clearly well below
waist/hip may support long; rules promote only ambiguous/unknown +
well_below_waist_hip, never explicit three_quarter, round collar + cuff
slits block it. (3) `cropped_garment` + `visible_limits` — bodice/waist
visible, hem out of frame = at most `probable_cropped`, limits stated, whole
garment primary; scrap/close-up still unverifiable. Hard pair untouched, no
lean. Tests pass incl. new guardrails.
- **POST-FIX REGRESSION/RETEST, NOT blind/field accuracy** (same photos, no
  longer pristine blind for prompt design; `retest-post-fix-report-2026-12-15.md`):
  Ember 1.1 exact ID re-verified from models list Dec 15, smoke first, 38/38
  exact 20-key schema, 41 calls, 397,188 tokens (final attempts), cost NOT
  returned (free window through Dec 15 only reported, no $0 claim). Decided
  21/32 (11 identified + 10 probable_cropped), **19 correct, 2 wrong**, 11
  uncertain, 0 unverifiable, candidates 22/32. Labelled 11: 5 decided, all
  correct. Inferred 21: 14 correct, 2 wrong, 5 uncertain. Known crops 7: 3
  probable_cropped (2 correct, 1 wrong #37), 4 uncertain; rest 25: 17/1/7.
  Strict hem rule classed 18/38 cropped. Both Chitralada uncertain pair, no
  lean; Amarin #9 still uncertain empty (ambiguous sleeves, 4 buttons). Two
  sabai 5x (blind 1.1: 1x) but one new overshoot: #12 Siwalai -> Chakkraphat
  (back fall read as pleated cloth); other wrong #37 crop -> Chakri.
  Ambiguous sleeves 10/38 (1.1 blind 16); model reported long itself on every
  well-below row, so rules promotion is test-guarded, not field-exercised.
  #74 Ruean Ton -> uncertain (true in candidates); #20 men's short read right
  but garment_count 2 -> uncertain, deliberately not tuned/re-run on this set.
- **Combined DINO+rules panel built locally** (`combined_panel.py`): rules
  decide, saved Dec 14 DINOv2 neighbours (LOO or ensemble-excluded, 32 rows)
  shown as evidence, disagreement flagged, DINO never overrides or forces/
  leans the hard pair, same-exhibit caveat in every output. No raw vectors on
  file, so a new photo needs a fresh DINO encode; panel says so, fakes nothing.

## NOT done
No field/blind test of the Dec 15 fixes on new garments/venues — the retest
above is a known-set regression only. No DINO encode for new photos, no
DINOv3 run (needs gated-model access), no app UI beyond the local CLI panel.
Regional/Hill Tribe stubs only. No UNESCO nomination form. #20 garment_count and #12
sabai overshoot left as recorded failure modes, not tuned on this set.
Ember 1.1 free window was reported through Dec 15 (feed item, not
independently verified); API returned no cost.

## Next steps
1) A field test of the fixed prompt/rules on new, labelled garments and
venues — the next honest accuracy test. 2) Regional and Hill Tribe whole
garments with labels, photographed or supplied with permission. 3) A primary
source on the Chitralada/Amarin fabric question. 4) Fresh DINO encoding for
new photographs. Museum gallery rules govern any photography; some galleries
prohibit it. Human verification remains required.
