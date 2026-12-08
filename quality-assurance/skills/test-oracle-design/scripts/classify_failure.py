#!/usr/bin/env python3
"""classify_failure.py — map a test failure to exactly one failure class.

Classes: product_defect | oracle_defect | env_flake | baseline_stale | spec_ambiguity
Precedence: explicit marker > spec_ambiguity > oracle_defect > baseline_stale >
env_flake > product_defect (default, low confidence, flagged for review).

Input: a JSON failure record (fields: failure_class/class, error_type, message,
stacktrace, retry_succeeded, baseline_expiry, oracle_validated) or a plain-text
log (scanned for the same signals).

Usage:  python3 scripts/classify_failure.py FAILURE.json|LOG.txt
Output: JSON {class, confidence, signals, rationale}; exit 0 always (classification
is a judgement, not a gate — the gate reads the class).
"""
import json
import re
import sys
import datetime

CLASSES = {"product_defect", "oracle_defect", "env_flake", "baseline_stale", "spec_ambiguity"}

SPEC_AMBIG = ["ambiguous", "unclear requirement", "missing acceptance criterion",
              "spec_ambiguity", "not decidable", "clarification needed"]
ORACLE_DEFECT = ["schema_mismatch", "oracle validation failed", "oracle_defect",
                 "malformed expected", "invalid oracle spec", "unknown field"]
BASELINE_STALE = ["baseline expired", "baseline_stale", "baseline missing", "baseline_source missing"]
ENV_FLAKE = ["timeout", "timed out", "connection refused", "connection reset",
             "econnrefused", "econnreset", "dns", "browser closed", "device offline",
             "502", "503", "504", "temporarily unavailable"]


def _blob(record):
    parts = [str(record.get(k, "")) for k in ("error_type", "message", "stacktrace")]
    return " ".join(parts).lower()


def _has(blob, patterns):
    return [p for p in patterns if p in blob]


def classify(record):
    signals = []

    # 1. explicit marker wins
    marker = record.get("failure_class") or record.get("class")
    if marker in CLASSES:
        return {"class": marker, "confidence": 0.95,
                "signals": [f"explicit marker: {marker}"],
                "rationale": "explicit failure_class marker present"}
    if marker:
        signals.append(f"unknown marker ignored: {marker!r}")

    blob = _blob(record)

    # 2. spec_ambiguity
    hits = _has(blob, SPEC_AMBIG)
    if hits:
        return {"class": "spec_ambiguity", "confidence": 0.85,
                "signals": signals + hits,
                "rationale": "failure text points at an undecidable requirement — reopen Gate 0"}

    # 3. oracle_defect
    hits = _has(blob, ORACLE_DEFECT)
    if hits:
        return {"class": "oracle_defect", "confidence": 0.85,
                "signals": signals + hits,
                "rationale": "the judgment machinery itself failed — revise the oracle spec"}

    # 4. baseline_stale
    hits = _has(blob, BASELINE_STALE)
    expiry = record.get("baseline_expiry")
    if isinstance(expiry, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", expiry):
        if datetime.date.fromisoformat(expiry) < datetime.date.today():
            hits.append(f"baseline_expiry {expiry} is in the past")
    if hits:
        return {"class": "baseline_stale", "confidence": 0.85,
                "signals": signals + hits,
                "rationale": "baseline comparison no longer meaningful — refresh or retire the baseline"}

    # 5. env_flake
    hits = _has(blob, ENV_FLAKE)
    if record.get("retry_succeeded") is True:
        hits.append("retry_succeeded=true")
    if hits:
        conf = 0.85 if "retry_succeeded=true" in hits else 0.70
        return {"class": "env_flake", "confidence": conf,
                "signals": signals + hits,
                "rationale": "transient/infrastructure failure — quarantine, never 'green on rerun'"}

    # 6. default: product_defect (a suspicion, not a verdict)
    signals.append("no discriminating signal matched")
    if record.get("oracle_validated") is False:
        signals.append("oracle_validated=false — oracle defect cannot be excluded")
        confidence = 0.50
    elif record.get("oracle_validated") is True:
        signals.append("assertion failure on a validated oracle")
        confidence = 0.70
    else:
        confidence = 0.50
    return {"class": "product_defect", "confidence": confidence, "signals": signals,
            "rationale": "defaulted to product_defect — manually review before creating a defect ticket"}


def main(argv):
    if len(argv) != 1:
        print(__doc__.strip())
        return 2
    path = argv[0]
    raw = sys.stdin.read() if path == "-" else open(path, "r", encoding="utf-8").read()
    try:
        record = json.loads(raw)
        if not isinstance(record, dict):
            raise ValueError("top-level JSON must be an object")
    except (ValueError, OSError):
        record = {"message": raw}
    print(json.dumps(classify(record), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
