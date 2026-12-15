# Blind test — Dec 14, 2026 (Ed authorized 22:53 ICT)

## Protocol
Ember `muse-ember-1.0` via Modal secret `meta-model-api`, one photo per call,
neutral shuffled IDs, generic feature prompt/schema only. No label, basis,
evidence, filename/path, caption, EXIF, or per-photo hint crossed; images
resized to 1024px JPEG in transit, originals not duplicated. Pre-batch
prompt fixes, documented in `blind_test_modal.py`: style names removed from
traps, `visible_label` dropped and signage/cards in-frame told to be ignored
(label leak), exact schema types, one generic principal-garment framing rule.
Smoke test first (exact schema, 4,364 tokens, result reused), then 37.
A 37-image single Modal input hung in blob upload with 0 tasks (no API
calls); rerun one image per input, same protocol. Rules unchanged during
scoring; no hardcoded per-photo overrides. 39 calls for 38 photos (one
retry, #39); usage returned for final attempts: 61,484 input / 220,562
output (211,570 reasoning) / 282,046 total tokens. Cost not returned by API.

## Results (32 scored; 6 uncertain rows descriptive only)
- **All scored:** decided 16/32, **12 correct, 4 wrong**; 16 undecided
  (9 uncertain, 7 unverifiable close crops). Candidates include true 14/32.
- **Labelled 11:** decided 2, both correct, 0 wrong; 9 undecided
  (6 uncertain, 3 unverifiable). Candidates include true 4/11.
- **Inferred 21:** decided 14, 10 correct, 4 wrong; 7 undecided.
  Candidates include true 10/21.
- Perfect decided: men's 5/5, Ruean Ton 2/2, Chakri 2/2 decided.
- Hard pair: both labelled Chitralada (#47, #50) uncertain
  Chitralada/Amarin as expected; labelled Amarin #9 uncertain with no
  candidates (sleeves ambiguous, 4 buttons counted) — coverage miss, not
  a wrong ID.
- Uncertain rows: 2/5 Chitralada-vs-Amarin landed on that candidate pair,
  3 uncertain empty (ambiguous sleeves); mixed group #44 called Chakri for
  the central garment under the principal-garment rule.

## Failure modes (extraction, not rules, in the main)
1. **Sabai undercount — all 4 wrong IDs.** Chakkraphat #35/#36/#39/#40 read
   as one sabai → Chakri. The QSMT back-fall trap overcorrected: Ember
   treated the contrasting purple pleated inner cloth as the back fall/reverse
   of the embroidered outer saphak. Two sabai was never reported in 38 photos.
2. **Ambiguous sleeves overuse.** The armless-mannequin trap made Ember
   refuse long sleeves on most long-sleeve garments (Siwalai #30/#32/#68,
   Boromphiman #10/#70, Amarin #9), so correct sabai/belt reads still could
   not decide. Cuffs below waist/hip were noted but not used.
3. **Cropped photos.** 7/32 scored rows are torso/mid-skirt crops Ember
   classed closeup → unverifiable (#11, #28, #37, #48, #61, #65, #73).
   The reference set is not all whole garments in frame; that is a photo-set
   limit, honestly reported, not relabelled.
4. Dusit #7: sabai_count null (ambiguous diagonal edge) blocked an otherwise
   correct sleeveless/beaded read. Button counts often 4 where 5 expected.

## Post-test fixes NOT applied (need a labelled retest)
Rebalance traps: pleated contrasting cloth under an embroidered saphak is a
second sabai even if it also falls at the back; cuffs well below waist on a
display form may support long. Consider a cropped-garment image_type that can
still decide on bodice construction. None of this was tuned into the scored
run above.

Files: `blind_test_modal.py`, `score_blind.py`, `blind-smoke.json`,
`blind-batch.json`, `blind-mapping-local.json`,
`blind-test-results-2026-12-14.json` (features + per-style + errors). No
images, no GitHub. Human verifies every identification.
