# Blind test, Ember 1.1 — Dec 14, 2026 (clean model comparison)

## Protocol
Exact model ID **`muse-ember-1.1`** verified before any image call from
`GET https://api.meta.ai/v1/models` via Modal secret `meta-model-api`
(HTTP 200; `muse-ember-1.1`, owned_by meta, listed alongside
`muse-ember-1.0`); key never printed or stored. Same 38 Ed-owned CHUDTHAI
exhibit photos, same neutral shuffled IDs (existing mapping read, not
rewritten), same frozen generic prompt/schema (verified byte-identical
PROMPT string to `blind_test_modal.py`), same deterministic rules, one image
per Modal input, 1024px JPEG in transit, no EXIF. No label, style name,
basis, evidence, filename/path, caption, or per-photo hint crossed; signage
told to be ignored. **Post-test trap fixes NOT applied** — this is a clean
model comparison only. Smoke first (item-001: exact 17-key schema,
`muse-ember-1.1` returned, 5,837 tokens, result reused), then 37. All 38
returned `muse-ember-1.1` and the exact schema; no extraction errors.
41 calls for 38 photos (3 retries: #24, #36, #65; first-attempt error not
retained by the frozen script). Usage returned for final attempts only:
61,484 input / 276,907 output (267,443 reasoning) / **338,391 total tokens**
vs 1.0's 61,484 / 220,562 (211,570 reasoning) / 282,046 — identical input,
+56,345 total (+20.0%), almost all reasoning. Cost not returned by API.

## Results (32 scored; 6 uncertain rows descriptive only)
- **All scored:** decided 14/32, **12 correct, 2 wrong**; 18 undecided
  (12 uncertain, 6 unverifiable close crops). Candidates include true 14/32.
  1.0: decided 16, 12 correct, 4 wrong, 16 undecided (9 uncertain,
  7 unverifiable), candidates 14/32. Same correct count, half the wrong IDs,
  two fewer decisions.
- **Labelled 11:** decided 3, **all 3 correct, 0 wrong**; 8 undecided
  (5 uncertain, 3 unverifiable). Candidates include true 5/11.
  1.0: decided 2, both correct, 9 undecided, candidates 4/11.
- **Inferred 21:** decided 11, 9 correct, 2 wrong; 10 undecided
  (7 uncertain, 3 unverifiable). Candidates include true 9/21.
  1.0: decided 14, 10 correct, 4 wrong, 7 undecided, candidates 10/21.
- Chakri 3/3 decided correct (1.0: 2/2, #48 was a crop); Ruean Ton 2/2;
  men's 2/2 decided but only 2/5 decided (1.0: 5/5 — see sleeves below).
- Hard pair unchanged in kind: labelled Chitralada #47 uncertain
  Chitralada/Amarin; #50 uncertain Ruean Ton/Chitralada/Amarin (sleeves went
  ambiguous, wider candidate set, true still included); labelled Amarin #9
  uncertain with no candidates (ambiguous sleeves, 4 buttons) — same
  coverage miss as 1.0.
- Uncertain rows (descriptive): 2/5 Chitralada-vs-Amarin landed on that pair
  (#13, #23; 1.0 had #15, #22 — different photos, same count), 3 uncertain
  empty (ambiguous sleeves); mixed group #44 again called Chakri for the
  central garment under the principal-garment rule.

## What changed, photo by photo (13 prediction/candidate changes)
Gains: #39 Chakkraphat now correct (two sabai reported — first time in
either run); #35 Chakkraphat wrong-Chakri → uncertain (sabai null);
#48 Chakri unverifiable → correct; #70 labelled Boromphiman uncertain →
correct (cuffs "well below waist/hip" read long). Losses: #24/#26/#27 men's
long-sleeve+sash correct → uncertain (ambiguous sleeves). Wrong-to-wrong:
#36 Chakkraphat Chakri → Siwalai. Candidate-only shuffles: #13/#23 gained
the Chitralada/Amarin pair, #15/#22 lost it, #50 widened.

## Failure modes vs 1.0
1. **Sabai — improved, not fixed.** 1.0 never reported two sabai in 38
   photos and all 4 wrong IDs were Chakkraphat→Chakri. 1.1 reports two sabai
   once (#39, correct: embroidered outer + red pleated cloth beneath) and
   goes honestly null on #35, but both remaining wrong IDs are still
   Chakkraphat sabai undercounts: #40 one sabai (plain fall read as
   back/reverse of the same cloth) → Chakri, and #36 one sabai with the dark
   purple hanging inner cloth misread as a long sleeve → Siwalai. Dusit #7
   sabai null again (cloth behind shoulder unattributable), same block.
2. **Ambiguous sleeves — worse overall.** Ambiguous in 16/38 vs 14/38 for
   1.0; long 8 vs 10. The armless-mannequin trap now also swallows all three
   men's long-sleeve+sash garments (#24/#26/#27: trousers and sash read
   correctly, cuffs at hip/hem level, still ambiguous), plus #50. Siwalai
   #30/#32/#68 and Boromphiman #10 and Amarin #9 remain blocked the same way.
   Only counterexamples: #70 and #13/#23 read long where 1.0 did not.
3. **Buttons — no improvement.** Amarin #9 and the uncertain hard-pair rows
   still 4 (one 3, #13) where 5 expected; #26 went 5→4 and #27 5→null
   (sash obscures the row — honest, but less coverage). 5s held on #19, #20,
   #47, #50, #74, #75. Front buttons null in 12/38 vs 9/38.
4. **Crops — one fewer.** 6/32 scored unverifiable (#11, #28, #37, #61, #65,
   #73) vs 7; #48 (lower hem out of frame) now classed whole_garment and
   decided correctly. Photo-set limit unchanged in kind.

## Verdict
Inference, from this one 38-photo set: Ember 1.1 is the safer extractor —
same 12 correct, wrong IDs halved (4→2), labelled coverage up (2→3 decided,
still 0 wrong) — but more conservative on sleeves, so total decisions fell
16→14 and tokens rose 20% (reasoning). It does not remove the need for the
post-test trap fixes listed in blind-test-report-2026-12-14.md (sabai
rebalance, cuff-below-waist long, cropped-garment type); those remain
unapplied and still need a labelled retest. Human verifies every
identification.

Files: `blind_test_ember_1-1_modal.py`,
`blind-test-ember-1-1-results-2026-12-14.json` (features + per-style +
errors + 1.0 comparison + prediction changes), this report. README and DINO
files untouched; no images, no GitHub.
