# Chud Thai Identification

**Public, noncommercial research into a careful question: can a photograph of a whole Thai garment be identified from its visible construction — and when should the answer honestly be “uncertain”?**

This is a small pilot, not a finished app and not an authority on Thai dress. A human verifies every identification. Uncertain stays uncertain, with no hidden lean.

## Why this exists

In December 2026, UNESCO inscribed **“Chud Thai: knowledge, craftsmanship and practices of the Thai national costume”** on the Representative List of the Intangible Cultural Heritage of Humanity (element 02321). News reports place the decision on December 2, 2026, in Xiamen; this project did not obtain the full nomination form or adopted decision text, and says so in [STATUS.md](STATUS.md).

Days later, Ed Prado photographed **CHUDTHAI: SACIT Craftsmanship — Timeless Elegance** at Siam Paragon in Bangkok (December 11–17, 2026), an exhibit of more than 30 ensembles covering all eight royal women's styles. Those real, labelled garments became the starting point.

Ed is an importer and reseller of Asian artisan textiles, not a maker. The larger purpose is conservation and learning: better identification helps garments keep their names, techniques, and cultural context instead of becoming anonymous “traditional clothing.”

> **Basis rule:** “Display exhibit should be basis of the identification. Since this is real world and owned. Then reliable articles etc.”

## What is being identified?

The eight women's Chud Thai Phra Ratchaniyom styles — Ruean Ton, Chitralada, Amarin, Boromphiman, Dusit, Chakri, Siwalai, and Chakkraphat — plus three men's Suea Phra Ratchathan forms: short-sleeved, long-sleeved, and long-sleeved with waist sash.

Textile is a separate layer, not a shortcut to style: yok brocade, mudmee/mat mi, khit, jok/chok, phrae wa, and plain weave are recorded separately. Color is context only and never identifies a style. Regional and Hill Tribe dress are currently stubs, not subtypes forced into the royal eight.

## How it works

1. **A vision model reports only what is visible.** It is explicitly told not to name the style: sleeves, collar, sabai count, bare shoulder, belt, buttons, pleats, beaded bodice, trousers, sash, cuff details, and the limits of the photograph.
2. **Deterministic construction rules decide.** Thirteen characteristics are recorded; eight currently decide in code. Often-hidden or disputed details remain corroboration.
3. **DINO nearest neighbours are evidence, not a judge.** Similar reference rows can be shown beside the rule result, but retrieval never overrides construction or forces an uncertain case.
4. **The whole garment comes first.** A close-up can support weave identification. A scrap alone is unverifiable. A cropped garment can be at most “probable,” with its visible limits stated.

Evidence is ranked: (1) Ed's owned exhibit photographs and labels; (2) exhibit QR sheets actually read, paraphrased; (3) Thai primary, scholarly, and museum sources; (4) English secondary sources. Commercial internet images are comparison or rejects only, never a training or reference basis. Articles never silently override a labelled garment; conflicts are flagged.

The exhibit set contains 75 images: 32 eligible outfit rows (11 labelled garments and 21 inferred), 6 uncertain, 24 details, and cards or screenshots. Seven eligible rows later proved to be torso or mid-skirt crops. **No photographs are included in this repository.**

## Honest results

| Test | Result | What it proves |
|---|---:|---|
| Ember 1.0, frozen blind test, 32 scored | 12 correct, 4 wrong, 16 undecided | First blind photo test; all four errors undercounted Chakkraphat sabai |
| Ember 1.1, same frozen protocol | 12 correct, 2 wrong, 18 undecided | Safer and more conservative, not more complete |
| DINOv2 leave-one-out retrieval | Top-1 21/32; top-3 26/32 | Useful neighbours, flattered by one exhibit, backgrounds, and repeated ensembles |
| DINOv2, same ensemble excluded | Top-1 16/32; top-3 20/32 | The more honest retrieval read |
| December 15 post-fix retest | 19 correct, 2 wrong, 11 uncertain | **Regression only — same photographs, not blind or field accuracy** |
| Evidence-derived sanity check | 27 decided matching labels, 11 uncertain, of 38 | Rule consistency only, not photo accuracy |

In the blind tests, both labelled Chitralada garments correctly remained Chitralada/Amarin uncertain. The post-fix retest includes a new “probable cropped” category, so its decided count is not directly comparable with the blind runs.

Full methods, counts, and failure modes are in [STATUS.md](STATUS.md) and the dated reports.

## What it gets wrong

- **Sabai are hard.** A pleated inner cloth can be mistaken for a back fall or lining; fixing that produced one opposite overshoot, where a Siwalai back fall was read as a second cloth.
- **Armless mannequins have no wrists.** Long versus three-quarter sleeves is often genuinely ambiguous.
- **Crops remove evidence.** If the hem and lower construction are out of frame, certainty should fall.
- **Buttons are miscounted, backgrounds leak into image similarity, and inferred labels are not museum labels.**
- **A correct easy case proves little.** The next honest accuracy test needs new, labelled garments in new venues.

### The hard pair: Chitralada or Amarin?

They share essentially the same cut: standing collar, long sleeves, separate blouse and sinh, no sabai. The distinction rests largely on fabric, occasion, and jewelry. Confirmed Amarin can photograph silver-grey or blue, and its top can be plain silk. Sheen in a whole-garment photograph does not prove metal thread.

Thai primary sources checked for this pilot do not provide a clean exclusive rule that metal thread always makes a garment Amarin, or settle silver thread and belt use to the standard needed here. A tidy internet table claiming otherwise traced back to a Google AI summary that sharpened a commercial guide. So the code returns **Chitralada/Amarin uncertain, without a lean**, until a reliable primary exclusion or dependable context exists. See [chitralada-vs-amarin.md](chitralada-vs-amarin.md).

That uncertainty is a feature. A confident wrong label is worse than an honest question.

## What is not included

- No exhibit, SACIT, Queen Sirikit Museum of Textiles, NBT, royal, or commercial photographs
- No exhibit sheets, placard images, QR destinations, or redistributed museum text
- No unsent correspondence, contact details, credentials, or local file paths
- No raw DINO vectors and no trained classifier
- No claim of field accuracy, museum approval, or cultural authority

`labels.json` therefore uses placeholder paths such as `photos-not-included/047.jpg`. Scripts that encode or extract features from photographs require a lawfully obtained local set supplied by the researcher.

## Run the pilot

No third-party packages are needed for the rules and tests:

```sh
python3 chud_thai_id.py examples/siwalai.json
python3 chud_thai_id.py examples/chitralada-vs-amarin.json
python3 tests/test_rules.py
python3 evaluate.py --from-evidence
python3 combined_panel.py examples/chitralada-vs-amarin.json --no 9 --text
```

`evaluate.py --from-evidence` is a sanity check derived from label evidence, not blind accuracy. Vision-model and DINO scripts document the dated research runs and require their own services, dependencies, access, and photographs; no keys are included.

## Next steps

1. Field-test the fixed prompt and rules on new, labelled garments and venues.
2. Add regional and Hill Tribe whole garments with labels and permission, as their own branches.
3. Find a primary museum or scholarly answer on Chitralada/Amarin fabric, silver thread, and belts.
4. Encode new photographs for DINO evidence without letting similarity decide.
5. Invite correction from textile scholars, curators, librarians, weavers, and wearers.

Museum rules govern photography; some galleries prohibit it.

## Research use and affiliation

This repository is **public noncommercial research, not for profit**, under the terms in [LICENSE.md](LICENSE.md). It is independent and is **not affiliated with or endorsed by** SACIT, the Queen Sirikit Museum of Textiles, Thailand's Ministry of Culture, UNESCO, Siam Paragon, NBT, or any royal household. Institution names identify sources and context only.

Corrections backed by labelled garments or primary sources are especially welcome. Please do not contribute photographs or text you do not have the right to share.
