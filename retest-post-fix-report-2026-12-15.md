# POST-FIX REGRESSION/RETEST — Dec 15, 2026 (NOT blind accuracy)

**This is not a blind test and not field accuracy.** Same 38 exhibit photos
as the Dec 14 blind runs, but the prompt/schema/rules now carry the generic
trap fixes those runs exposed, so the photos are no longer pristine blind
for prompt design. Read every number below as a labelled regression/retest
on a known set. The frozen Dec 14 blind numbers remain the only blind ones.

## What changed before this run (generic only, no per-photo tuning)
- **Sabai rebalance:** new visible field `pleated_cloth_beneath_outer_sabai`.
  A pleated contrasting cloth with its own edge/drape beneath an embroidered
  outer shoulder cloth is a second sabai even if it also falls at the back.
  A back fall/reverse/lining alone is still not a second sabai; camouflaged
  diagonal edge still `sabai_count` null, never 0; diagonal chain/insignia
  still not a sabai. Rules: that field true with an undercount/null gives two
  sabai; true with `sabai_count` 0 stays uncertain (contradiction).
- **Sleeve rebalance:** new `cuff_position` field. Armless-mannequin caution
  kept, but cuffs clearly well below waist/hip (at/below hip, not merely just
  below waist) may support long sleeves. Rules promote only
  ambiguous/unknown + `well_below_waist_hip`, never an explicit
  three_quarter, and round collar + cuff slits block the shortcut.
- **Cropped garment:** new `cropped_garment` image type + `visible_limits`.
  Bodice/torso + waist visible, hem/lower construction out of frame can give
  at most `probable_cropped`, with limits stated and "whole garment remains
  primary" in the output. Scrap/close-up alone is still unverifiable.
- Hard pair untouched: Chitralada/Amarin uncertain without a lean; sheen,
  hue, jewelry, fabric close-ups still never decide it. Invisible zippers
  still not features. Tests guard all of the above
  (`python3 tests/test_rules.py` passes, incl. Dec 15 trap fixes + panel).

## Protocol
Exact model ID **`muse-ember-1.1`** re-verified Dec 15 from
`GET https://api.meta.ai/v1/models` via Modal secret `meta-model-api`
(HTTP 200; key never printed/stored) before any image call. Same 38 photos,
same neutral IDs (existing mapping read, not rewritten), sanitized generic
prompt (style names checked absent), signage ignored, no
labels/paths/EXIF/captions/per-photo hints in calls, 1024px JPEG in transit,
one image per Modal input. Smoke first (exact 20-key schema, 7,972 tokens,
result reused), then 37. All 38 returned `muse-ember-1.1` and the exact
20-key schema; no extraction errors. 41 calls for 38 photos (3 retries:
#35, #37, #48; usage is final attempts only). Tokens: 71,516 input /
325,672 output (314,083 reasoning) / **397,188 total**, vs 1.1 blind
338,391 (+17.4%; longer prompt/schema). **Cost not returned by the API.**
The Ember 1.1 free window through Dec 15 was only reported (feed item), not
independently verified — no free/$0 claim is made.

## Results (32 scored; 6 uncertain rows descriptive only)
Decided includes `probable_cropped` (10 of the 21), so "decided" is weaker
than in the blind runs, where crops were unverifiable.
- **All scored:** decided 21/32 (11 identified + 10 probable_cropped),
  **19 correct, 2 wrong**; 11 undecided, all uncertain, 0 unverifiable.
  Candidates include true 22/32.
  Frozen blind: 1.0 decided 16, 12 correct, 4 wrong, 16 undecided,
  candidates 14/32. 1.1 decided 14, 12 correct, 2 wrong, 18 undecided,
  candidates 14/32.
- **Labelled 11:** decided 5, **all 5 correct, 0 wrong** (3 identified +
  2 probable_cropped); 6 uncertain. Candidates 7/11.
  Blind 1.0: 2 decided, both correct. Blind 1.1: 3 decided, all correct.
- **Inferred 21:** decided 16, 14 correct, 2 wrong; 5 uncertain.
  Candidates 15/21. Blind 1.1: 11 decided, 9 correct, 2 wrong.
- **Known Dec 14 crops 7** (#11/#28/#37/#48/#61/#65/#73): decided 3, all
  probable_cropped, 2 correct, 1 wrong (#37); 4 uncertain. Blind 1.1: 6
  unverifiable + #48 correct as whole. **Rest 25:** decided 18, 17 correct,
  1 wrong, 7 uncertain.
- **Reported image type:** the strict hem rule classed 18/38 cropped (16/32
  scored), far more than the 7 known torso crops — several garments the
  blind runs called whole are now honestly cropped. Reported cropped 16:
  10 decided, 9 correct, 1 wrong. Reported whole 16: 11 decided,
  10 correct, 1 wrong.
- Per style (decided correct/wrong of n): Chakkraphat 4/1 of 5, Chakri 3/0
  of 3, Dusit 3/0 of 3, Siwalai 2/1 of 7 (4 uncertain), Boromphiman 2/0 of 4,
  Ruean Ton 1/0 of 2, men's long 1/0, men's long+sash 3/0 of 3, men's short
  0 of 1, Chitralada 0 of 2, Amarin 0 of 1.
- **Hard pair:** both labelled Chitralada (#47, #50) uncertain
  Chitralada/Amarin with no lean (#50's candidate set narrowed back from
  Ruean Ton/Chitralada/Amarin). Labelled Amarin #9 still uncertain with no
  candidates — ambiguous sleeves (cuffs just below waist, correctly not
  `well_below`), 4 buttons. Same coverage miss as both blind runs, not a
  wrong ID and not a lean.
- Uncertain rows (descriptive): 3/5 Chitralada-vs-Amarin landed on that pair
  (#13, #15, #23; blind runs 2/5), 2 uncertain empty; mixed group #44 now
  uncertain (sabai null) instead of a central-garment Chakri call.

## Failure modes — what the fixes did and did not do
1. **Sabai: undercount mostly fixed, one overshoot.** Two sabai reported 5
   times (blind 1.0: 0, 1.1: 1), pleated-beneath true on exactly those 5.
   #35/#36/#39/#40 Chakkraphat now correct. But **#12 Siwalai (inferred),
   correct in blind 1.1, is now wrong Chakkraphat**: a dark contrasting back
   fall was read as a separately edged pleated cloth. The rebalance can
   overcorrect the other way; same-exhibit, one photo, but real. Other wrong
   ID: **#37 Chakkraphat crop → Chakri** (probable_cropped; no pleated cloth
   visible in the crop). Dusit #7's sabai-null block is gone (now correct).
2. **Sleeves: better, model-side.** Ambiguous 10/38 (blind 1.1: 16, 1.0: 14),
   long 14 (1.1: 8). Every `well_below_waist_hip` row was reported long by
   the model itself, so the rules promotion never had to fire in this run —
   it is test-guarded, not yet field-exercised. Men's long+sash 3/3 back
   (1.1 blind: 0/3 decided). Still blocked honestly: cuffs at/near waist
   (#9, #10, #30) or out of frame in crops (#11, #28, #65, #73). Loss: #74
   Ruean Ton correct → uncertain Ruean Ton/Chitralada/Amarin (ambiguous
   sleeves; true still in candidates). New miss: #20 men's short-sleeve read
   correctly but `garment_count` 2 (top + trousers) → uncertain. Not fixed
   or re-run here — that would be tuning on this same set.
3. **Crops: no longer thrown away, not upgraded to whole.** 0 unverifiable;
   crop calls are `probable_cropped` with limits. Cost of the strict hem
   rule: 18/38 cropped, so probable is now common. Whole garment remains
   primary for any real identification.
4. **Buttons unchanged:** 4s and nulls still common (5 reported 6/38,
   4 reported 7/38, null 13/38); #9 still 4.

## Verdict
Inference, from this known 38-photo set only: the generic fixes recover real
coverage (correct 12 → 19, candidates 14 → 22, labelled 5/5 decided, wrong
IDs still 2) without loosening the hard pair — but 10 of 21 decisions are
probable_cropped, the sabai rebalance produced one new overshoot (#12), and
none of this is blind or field accuracy. The next honest test is new
garments/venues (OTOP/Chiang Mai), not another pass over these photos.
Human verifies every identification.

Files: `retest_post_fix_modal.py`, `score_retest.py`,
`retest-post-fix-smoke.json`, `retest-post-fix-batch.json`,
`retest-post-fix-results-2026-12-15.json` (features + per-style + frozen
comparison + changes; no images), this report. No GitHub, no publishing.
