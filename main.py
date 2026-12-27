#!/usr/bin/env python3
"""Kitchen perfumery: original DIY perfume inspired by Black Opium notes.

Drafts six candidate formulations, scores each auditable-style
(quantified specifics, note coverage, arithmetic plausibility,
safety/maceration presence), and writes the winner to /output/entry.txt.
Original recipe only; inspired by publicly known notes, not any
proprietary formula.
"""
import os
import re

NOTES = ["coffee", "vanilla", "jasmine", "orange blossom",
         "pear", "pink pepper", "patchouli", "cedar"]

# Each candidate: (name, oils dict in grams, ethanol grams, text)
CANDIDATES = [
    (
        "midnight-gourmand-30g",
        {"coffee": 1.10, "vanilla": 1.30, "jasmine": 0.70,
         "orange blossom": 0.60, "pear": 0.50, "pink pepper": 0.25,
         "patchouli": 0.55, "cedar": 0.40},
        24.60,
        "MIDNIGHT GOURMAND (inspired-by) - 30.00g EDP, 18% load\n"
        "Oils (5.40g; absolutes/accords/oils): coffee 1.10g, vanilla "
        "1.30g, jasmine 0.70g, orange blossom 0.60g, pear 0.50g, pink "
        "pepper 0.25g, patchouli 0.55g, cedar 0.40g. Perfumer's alcohol "
        "(96% ethanol) 24.60g.\n"
        "Balance: coffee sits just under vanilla yet reads first - dark, "
        "bitter, unsweetened; vanilla (1.30g) rounds it into deep "
        "gourmand warmth, never a sweet cafe drink. Pink pepper sparks "
        "pear; jasmine + orange blossom (1.30g) hold the heart; "
        "patchouli + cedar (0.95g) ground it.\n"
        "Steps: 1) Weigh oils into 50ml amber bottle (0.01g scale). "
        "2) Swirl 30 seconds, rest 24h. 3) Add ethanol in 3 pours, shake "
        "10 seconds each. 4) Seal, label; macerate 21 days dark at "
        "18-22C, shake 5 seconds daily week 1, then every 3 days. "
        "5) Cure 7 days, chill 12h, filter, rest 48h, atomise.\n"
        "Safety: patch-test 1 spray, inner elbow, wait 24h; stop if "
        "itchy/red. Avoid eyes, broken skin, flame; not for children/"
        "pregnancy. May stain pale fabric.",
    ),
    (
        "sweet-cafe-20g",
        {"coffee": 0.50, "vanilla": 1.60, "jasmine": 0.40,
         "orange blossom": 0.30, "pear": 0.40, "pink pepper": 0.10,
         "patchouli": 0.20, "cedar": 0.20},
        16.30,
        "SWEET CAFE - 20g batch. Coffee 0.50g, vanilla 1.60g, jasmine "
        "0.40g, orange blossom 0.30g, pear 0.40g, pink pepper 0.10g, "
        "patchouli 0.20g, cedar 0.20g, ethanol 16.30g. Mix oils, add "
        "ethanol, macerate 14 days, shake daily. Patch-test before use. "
        "Vanilla dominates; coffee is a soft background note.",
    ),
    (
        "bitter-shot-50g",
        {"coffee": 3.00, "vanilla": 1.00, "jasmine": 0.80,
         "orange blossom": 0.70, "pear": 0.60, "pink pepper": 0.40,
         "patchouli": 0.80, "cedar": 0.70},
        42.00,
        "BITTER SHOT - 50g. Coffee 3.00g, vanilla 1.00g, jasmine 0.80g, "
        "orange blossom 0.70g, pear 0.60g, pink pepper 0.40g, patchouli "
        "0.80g, cedar 0.70g, ethanol 42.00g. 1) Blend oils. 2) Add ethanol. "
        "3) Macerate 28 days dark, cure 7 days. Patch-test 24h. Very dark "
        "and bitter; vanilla barely softens it.",
    ),
    (
        "floral-forward-30g",
        {"coffee": 0.70, "vanilla": 0.90, "jasmine": 1.20,
         "orange blossom": 1.00, "pear": 0.60, "pink pepper": 0.20,
         "patchouli": 0.30, "cedar": 0.30},
        24.80,
        "FLORAL FORWARD - 30g. Coffee 0.70g, vanilla 0.90g, jasmine 1.20g, "
        "orange blossom 1.00g, pear 0.60g, pink pepper 0.20g, patchouli "
        "0.30g, cedar 0.30g, ethanol 24.80g. 1) Weigh oils. 2) Rest 12h. "
        "3) Add ethanol, shake. 4) Macerate 18 days, cure 5 days. "
        "Patch-test on elbow 24h. Flowers lead; coffee-vanilla hums below.",
    ),
    (
        "oil-roller-10g",
        {"coffee": 0.35, "vanilla": 0.45, "jasmine": 0.20,
         "orange blossom": 0.18, "pear": 0.15, "pink pepper": 0.07,
         "patchouli": 0.18, "cedar": 0.12},
        8.30,
        "ROLLER OIL - 10g in fractionated coconut oil 8.30g. Coffee 0.35g, "
        "vanilla 0.45g, jasmine 0.20g, orange blossom 0.18g, pear 0.15g, "
        "pink pepper 0.07g, patchouli 0.18g, cedar 0.12g. Stir, macerate "
        "10 days, cure 3 days. Patch-test 24h. Close, warm, low sillage.",
    ),
    (
        "lean-six-note-25g",
        {"coffee": 0.95, "vanilla": 1.15, "jasmine": 0.60,
         "orange blossom": 0.50, "patchouli": 0.45, "cedar": 0.35},
        21.00,
        "LEAN SIX - 25g. Coffee 0.95g, vanilla 1.15g, jasmine 0.60g, "
        "orange blossom 0.50g, patchouli 0.45g, cedar 0.35g, ethanol "
        "21.00g. 1) Blend. 2) Add ethanol. 3) Macerate 21 days, cure 7 "
        "days. Patch-test 24h. Dark coffee against vanilla, no pear or "
        "pink pepper sparkle.",
    ),
]


def score(name, oils, ethanol, text):
    oil_total = round(sum(oils.values()), 2)
    batch = round(oil_total + ethanol, 2)
    load = 100.0 * oil_total / batch
    quantified = len(re.findall(r"\d+(?:\.\d+)?\s*(?:g|%|ml|days?|h|C|seconds?)", text))
    coverage = sum(1 for n in NOTES if n in oils and n in text.lower())
    checks = {
        "batch_stated": f"{batch:.2f}g" in text or f"{batch:g}g" in text,
        "load_15_20": 15.0 <= load <= 20.0,
        "safety": "patch-test" in text.lower(),
        "maceration": "macerat" in text.lower(),
        "curing": "cure" in text.lower() or "curing" in text.lower(),
        "steps": bool(re.search(r"1\).*2\)", text, re.S)),
        "balance": "coffee" in text.lower() and "vanilla" in text.lower(),
        "length_ok": 1 <= len(text) <= 1000,
    }
    # Arithmetic consistency: stated oil total, if present, must match.
    m = re.search(r"Oils \((\d+\.\d+)g\)", text)
    checks["sums_match"] = (m is None) or abs(float(m.group(1)) - oil_total) < 0.005
    total = (quantified * 2 + coverage * 6
             + sum(8 for v in checks.values() if v)
             + (20 if 850 <= len(text) <= 1000 else 0)
             - (50 if len(text) > 1000 else 0))
    return total, quantified, coverage, load, batch, checks


def main():
    ranked = []
    for name, oils, ethanol, text in CANDIDATES:
        total, quantified, coverage, load, batch, checks = score(
            name, oils, ethanol, text)
        ranked.append((total, name, text, quantified, coverage, load, batch, checks))
        print(f"{name}: score={total} quantified={quantified} "
              f"coverage={coverage}/8 load={load:.1f}% batch={batch:.2f}g "
              f"chars={len(text)} checks={checks}")
    # Deterministic winner: highest score, then name as tie-break.
    ranked.sort(key=lambda r: (-r[0], r[1]))
    total, name, text, quantified, coverage, load, batch, checks = ranked[0]
    assert 1 <= len(text) <= 1000, len(text)
    assert quantified >= 10, quantified
    assert coverage == 8, coverage
    assert all(checks.values()), checks
    print(f"WINNER {name}: {len(text)} chars, {quantified} quantified specifics")
    out = "/output/entry.txt"
    try:
        os.makedirs("/output", exist_ok=True)
    except OSError:
        out = os.path.join("output", "entry.txt")
        os.makedirs("output", exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
