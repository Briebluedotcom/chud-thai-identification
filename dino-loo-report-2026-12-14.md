# DINO leave-one-out retrieval — Dec 14, 2026 (Ed authorized)

## Protocol
Tier 1 only: the 32 `dino_reference_eligible` exhibit rows in labels.json
(11 labelled, 21 inferred; uncertain/details/placards excluded). No
QSMT/NBT/commercial images. Originals read in place, EXIF-transposed,
neutral-grey padded to square (full frame survives the square model input,
no centre crop), 512px JPEG in memory only, one Modal T4 container
(~35 s local run; cost not returned by Modal). CLS token, L2-normalized,
cosine nearest neighbours, query left out. Exact-style match: top-1 = nearest
neighbour same style; top-3 = any of the three nearest same style. No images
or raw vectors saved; transient contact sheets deleted after checking.

**Model: `facebook/dinov2-large` (DINOv2 ViT-L/14, 1024-dim, Apache-2.0,
ungated)** — the proven Provenance v0 route and HF cache volume. Why not
DINOv3: access was approved Dec 2 (all 13 repos incl. ViT-L), but the records
say a Hugging Face access token for Modal was still the remaining step, and
`modal secret list` on Dec 14 showed only one secret name, `meta-model-api`
(names only checked, no values). Gated DINOv3 weights cannot be pulled on
Modal until Ed creates an HF token secret. Commit hash was not returned by
the cached config.

## Results — leave-one-out (query out only)
- **Overall: top-1 21/32 (65.6%), top-3 26/32 (81.3%).** Three rows can
  never match exactly — the only Amarin (#9) and the singleton men's
  long-sleeve (#19) / short-sleeve (#20). Possible-only: **21/29 top-1,
  26/29 top-3**.
- Labelled 11: top-1 7, top-3 10 (possible-only 7/10, 10/10).
  Inferred 21: top-1 14, top-3 16 (possible-only 14/19, 16/19).
- Crops (blind-test closeups #11, #28, #37, #48, #61, #65, #73): top-1 6/7,
  top-3 7/7. Whole 25: top-1 15, top-3 19 (possible-only 15/22, 19/22).
  Crops doing better is a small-n, same-exhibit result — torso crops are
  mostly distinctive brocade/sabai, and wide shots carry rival garments —
  not evidence crops are generally better.
- Per style (top-1/top-3): Chakkraphat 5/5, 5/5; Chakri 3/3, 3/3;
  Siwalai 6/7, 6/7; Boromphiman 2/4, 4/4; Dusit 1/3, 2/3;
  Chitralada 1/2, 2/2; Ruean Ton 0/2, 1/2; men's long-sleeve+sash 3/3, 3/3;
  Amarin 0/1, men's long 0/1, men's short 0/1 (all three exact-match
  impossible; #19/#20's three nearest are nonetheless all men's forms).

## Same-ensemble leakage — the headline caveat
Viewing all 32 photos verified 11 repeated-ensemble groups (distinctive
colour/pattern/jewellery + matching label evidence): [11,12], [24,26,27],
[28,30,32], [35,36,37], [39,40], [45,48], [47,50], [57,61], [65,68],
[70,73], [74,75]. #9 vs #47/#50 (different sinh) and #10 vs #18 (different
top/sinh) were checked closely and not grouped. In plain LOO, 9/32 nearest
neighbours are another photo of the same ensemble (highest pair #26–#27,
cosine 0.9791), so the numbers above partly measure re-photograph matching.

**Ensemble-excluded** (query's whole ensemble removed from the pool):
- Overall top-1 16/32, top-3 20/32; but only 22 rows still have any same-style
  reference (Chitralada, Ruean Ton, Amarin and each men's substyle have one
  ensemble each). **Possible-only: top-1 16/22 (72.7%), top-3 20/22 (90.9%).**
- Labelled possible 6/8 top-1, 8/8 top-3; inferred possible 10/14, 12/14;
  crops 6/7, 7/7; whole possible 10/15, 13/15.
- Per style: Chakri 3/3, 3/3; Chakkraphat 4/5, 5/5; Siwalai 6/7, 6/7;
  Boromphiman 2/4, 4/4; Dusit 1/3, 2/3; the one-ensemble styles 0 by
  construction, not by failure.
- Remaining misses are scene shots: #12 (wide Siwalai among rivals → #10
  Boromphiman 0.8860), #7 (gold Dusit → #12/#10, its own display cluster),
  #57 (→ #70, shared dark-wall display), #73 crop (→ #11 brocade),
  #40 (→ #45 Chakri, sabai family), #10 (→ #12).

## Chitralada / Amarin hard pair
DINO does not separate it — it reproduces the rules' uncertainty visually.
Labelled Amarin #9's nearest are Chitralada #47 (0.9479) and #50 (0.9249),
then Ruean Ton #74 (0.9050). Chitralada #47's nearest neighbour is Amarin
#9 at 0.9479, a hair above its own ensemble #50 at 0.9478; #50 ranks #47
first, #9 second. Ruean Ton #74/#75 also retrieve this pink buttoned-suit
cluster first. Colour/pose/background are doing real work here (both hard-pair
ensembles are pink); retrieval can show the cluster, never decide the pair.

## Honest limits
Retrieval evidence, not a classifier and not field accuracy: one exhibit,
same mannequins/lighting/backgrounds, background garments leak across frames
(#7/#8 share a scene; #50 has other pink/teal ensembles behind it), 21/32
labels inferred, several styles represented by a single ensemble, and
exact-style scoring punishes singleton men's substyles. Useful reading:
beside the rule result, DINO neighbours are a credible "looks like these
exhibit garments" panel — strongest for sabai/brocade styles, weakest exactly
where construction is near-identical. Next real test needs new garments/
venues (Chiang Mai) and, if Ed creates the HF secret, a DINOv3 rerun.

Files: `dino_loo_modal.py`, `dino-loo-results-2026-12-14.json`
(neighbours/scores/pairs only). Human verifies every identification.
