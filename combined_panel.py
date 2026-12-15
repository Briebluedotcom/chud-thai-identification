#!/usr/bin/env python3
"""Combined rules + DINO evidence panel (local, Dec 15 2026).

Shows the deterministic rule result beside saved DINOv2 nearest neighbours
as evidence for a human. DINO is retrieval evidence only: it never decides,
never overrides the rules, and in particular never turns an uncertain
Chitralada/Amarin hard pair into a forced identification or a lean.
Disagreement is flagged for the human, not resolved by the code.

Neighbours come from the saved Dec 14 leave-one-out run
(dino-loo-results-2026-12-14.json, facebook/dinov2-large, 32 Tier 1 rows;
no raw vectors were saved). So this panel can show neighbours for those 32
exhibit rows by --no; a brand-new photo needs a fresh DINO encode (Modal;
DINOv3 still needs an HF secret) and the panel says so instead of faking it.

Same-exhibit caveat is printed in every output: one exhibit, same
mannequins/lighting/backgrounds, 21/32 labels inferred, same-ensemble
photos flatter plain LOO. Human verifies every identification.

Examples:
    python3 combined_panel.py examples/siwalai.json
    python3 combined_panel.py features.json --no 9
    python3 combined_panel.py features.json --no 9 --ensemble-excluded --text
"""
import argparse, json
from pathlib import Path
from chud_thai_id import identify

ROOT = Path(__file__).parent
CAVEAT = ("DINO neighbours are same-exhibit retrieval evidence, not a "
          "classifier or field accuracy: one exhibit, same mannequins/"
          "lighting/backgrounds, 21/32 labels inferred, background garments "
          "leak across frames, and plain leave-one-out is flattered by "
          "same-ensemble photos. Human verifies.")

def saved_neighbours(no, ensemble_excluded=False):
    d = json.loads((ROOT / "dino-loo-results-2026-12-14.json").read_text())
    section = "ensemble_excluded" if ensemble_excluded else "leave_one_out"
    row = next((r for r in d[section]["rows"] if r["no"] == no), None)
    if row is None:
        return None, d["meta"], section
    return row["neighbours"], d["meta"], section

def panel(features, no=None, ensemble_excluded=False, neighbours=None):
    rules = identify(features)
    meta = section = None
    if neighbours is None and no is not None:
        neighbours, meta, section = saved_neighbours(no, ensemble_excluded)
    hard_pair = rules["style"] is None and set(rules["candidates"]) == {"Chitralada", "Amarin"}
    flags = []
    if neighbours:
        top = neighbours[0]["style"]
        if hard_pair:
            flags.append("hard pair: DINO neighbours shown as a look-alike cluster only; "
                         "result stays uncertain without a lean")
        elif rules["style"] and top != rules["style"]:
            flags.append(f"disagreement for human review: rules={rules['style']}, "
                         f"nearest DINO neighbour={top}; code does not resolve this")
        elif rules["style"] is None:
            flags.append("rules uncertain; DINO neighbours are evidence only, not a decision")
    return {
        "decision": rules,  # the rules alone decide; DINO never edits this
        "dino_evidence": {
            "available": bool(neighbours),
            "neighbours": neighbours or [],
            "source": (f"saved Dec 14 {section} run, {meta['model']}, 32 Tier 1 rows"
                       if meta else ("supplied neighbours" if neighbours else
                       "no saved neighbours for this photo; a new photo needs a fresh "
                       "DINO encode (no raw vectors on file, DINOv3 needs an HF secret)")),
            "caveat": CAVEAT,
        },
        "flags": flags,
        "human_verify": True,
    }

def as_text(p):
    r = p["decision"]
    lines = [f"Rules: {r['style'] or 'uncertain'} ({r['status']})"
             + (f" candidates={r['candidates']}" if not r["style"] and r["candidates"] else ""),
             "  evidence: " + "; ".join(r["evidence"])]
    if r.get("limits"):
        lines.append("  limits: " + "; ".join(r["limits"]))
    d = p["dino_evidence"]
    if d["available"]:
        lines.append("DINO nearest exhibit garments (evidence only):")
        lines += [f"  #{n['no']} {n['style']} ({n['label_basis']}) cosine {n['cosine']}"
                  + (" [same ensemble]" if n.get("same_ensemble") else "")
                  for n in d["neighbours"]]
    else:
        lines.append("DINO: " + d["source"])
    lines += ["Flag: " + f for f in p["flags"]]
    lines.append("Caveat: " + d["caveat"])
    return "\n".join(lines)

def main():
    a = argparse.ArgumentParser()
    a.add_argument("features_json"); a.add_argument("--no", type=int)
    a.add_argument("--ensemble-excluded", action="store_true")
    a.add_argument("--text", action="store_true"); args = a.parse_args()
    p = panel(json.loads(Path(args.features_json).read_text()), args.no, args.ensemble_excluded)
    print(as_text(p) if args.text else json.dumps(p, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
