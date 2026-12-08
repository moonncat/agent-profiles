#!/usr/bin/env python3
"""score_strength.py — oracle strength metrics: mutation score + golden-set accuracy.

Input JSON:
{
  "mutants": [{"id", "operator", "oracle_id", "killed", "killed_by"}],
  "golden": [{"id", "expected", "actual"}]
}
- mutation score per oracle = killed / attributed (oracle_id match), overall = killed / total
- golden accuracy = matching decisions / total; mismatches are skill defects

Usage:  python3 scripts/score_strength.py RESULTS.json [--min-score 1.0] [--json]
Exit:   0 = both metrics >= min-score | 1 = below threshold | 2 = usage/input error
"""
import json
import sys


def score(results):
    mutants = results.get("mutants") or []
    golden = results.get("golden") or []
    if not mutants and not golden:
        raise ValueError("input needs at least one of: mutants, golden")

    per_oracle = {}
    for m in mutants:
        oid = m.get("oracle_id") or m.get("killed_by") or "unattributed"
        slot = per_oracle.setdefault(oid, {"attributed": 0, "killed": 0, "survivors": []})
        slot["attributed"] += 1
        if m.get("killed"):
            slot["killed"] += 1
        else:
            slot["survivors"].append({"id": m.get("id"), "operator": m.get("operator")})

    total = len(mutants)
    killed = sum(1 for m in mutants if m.get("killed"))
    mutation_score = (killed / total) if total else None

    golden_mismatches = [
        {"id": g.get("id"), "expected": g.get("expected"), "actual": g.get("actual")}
        for g in golden if g.get("expected") != g.get("actual")
    ]
    golden_accuracy = ((len(golden) - len(golden_mismatches)) / len(golden)) if golden else None

    return {
        "mutation": {
            "total_mutants": total,
            "killed": killed,
            "survived": total - killed,
            "score": round(mutation_score, 4) if mutation_score is not None else None,
            "per_oracle": {
                oid: {
                    "attributed": s["attributed"],
                    "killed": s["killed"],
                    "score": round(s["killed"] / s["attributed"], 4) if s["attributed"] else None,
                    "survivors": s["survivors"],
                } for oid, s in sorted(per_oracle.items())
            },
        },
        "golden": {
            "total": len(golden),
            "mismatches": golden_mismatches,
            "accuracy": round(golden_accuracy, 4) if golden_accuracy is not None else None,
        },
    }


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    as_json = "--json" in argv
    min_score = 1.0
    if "--min-score" in argv:
        i = argv.index("--min-score")
        try:
            min_score = float(argv[i + 1])
        except (IndexError, ValueError):
            print("--min-score needs a number")
            return 2
    if len(args) != 1:
        print(__doc__.strip())
        return 2
    try:
        results = json.load(open(args[0], "r", encoding="utf-8"))
        report = score(results)
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2

    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        mut = report["mutation"]
        print(f"mutation score: {mut['killed']}/{mut['total_mutants']} = {mut['score']}")
        for oid, s in mut["per_oracle"].items():
            surv = ", ".join(f"{x['id']}({x['operator']})" for x in s["survivors"]) or "-"
            print(f"  {oid}: {s['killed']}/{s['attributed']} = {s['score']}  survivors: {surv}")
        gld = report["golden"]
        print(f"golden accuracy: {gld['total'] - len(gld['mismatches'])}/{gld['total']} = {gld['accuracy']}")
        for mm in gld["mismatches"]:
            print(f"  MISMATCH {mm['id']}: expected={mm['expected']!r} actual={mm['actual']!r}")

    weak = [
        (oid, s) for oid, s in report["mutation"]["per_oracle"].items()
        if s["score"] is not None and s["score"] < min_score
    ]
    golden_fail = report["golden"]["accuracy"] is not None and report["golden"]["accuracy"] < min_score
    return 1 if weak or golden_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
