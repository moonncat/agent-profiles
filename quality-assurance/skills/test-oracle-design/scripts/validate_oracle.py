#!/usr/bin/env python3
"""validate_oracle.py — schema + semantic constraint validation for oracle-spec.yaml.

Zero-dependency: uses PyYAML when importable, otherwise a built-in loader for the
oracle-spec YAML subset (block maps/lists, flow maps/lists, quoted & plain scalars,
comments). Unsupported in the built-in loader: block scalars (| >), anchors, aliases.

Usage:  python3 scripts/validate_oracle.py SPEC.yaml [--json]
Exit:   0 = pass (warnings allowed) | 1 = fail (errors) | 2 = usage/parse error
"""
import json
import re
import sys
import datetime

REQUIRED = ["oracle_id", "requirement_id", "intent", "type", "falsification", "risk_tier"]
TYPES = {"specification", "metamorphic", "differential", "property",
         "derived_baseline", "rubric", "statistical"}
TYPE_RULES = {
    "derived_baseline": ["baseline_source", "expiry"],
    "statistical": ["tolerance", "sampling"],
    "rubric": ["schema_ref", "allowed_values"],
}
FAILURE_CLASSES = {"product_defect", "oracle_defect", "env_flake", "baseline_stale", "spec_ambiguity"}
RISK_TIERS = {"low", "medium", "high"}
STATUSES = {"draft", "reviewed", "signed"}
EXPECTED_KINDS = {"assertion", "relation", "distribution", "score"}
AGGREGATIONS = {"all", "majority", "mean", "median", "max", "min"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SMOKE_RE = re.compile(
    r"^\s*(no\s+error|not\s+throw|doesn'?t\s+throw|returns?\s+200|"
    r"resp\.status\s*==\s*200)\s*$", re.I)
INTERNAL_REF_RE = re.compile(r"src/|def\s+\w+\(")


# ---------------------------------------------------------------- mini YAML
class MiniYamlError(ValueError):
    pass


def _strip_comment(line):
    out = []
    quote = None
    i = 0
    while i < len(line):
        ch = line[i]
        if quote:
            out.append(ch)
            if ch == quote and (quote == "'" or line[i - 1] != "\\"):
                quote = None
        elif ch in ('"', "'"):
            quote = ch
            out.append(ch)
        elif ch == "#" and (not out or out[-1] in " \t"):
            break
        else:
            out.append(ch)
        i += 1
    return "".join(out).rstrip()


def _parse_scalar(tok):
    tok = tok.strip()
    if tok == "" or tok in ("~", "null", "Null", "NULL"):
        return None
    if tok in ("true", "True", "TRUE"):
        return True
    if tok in ("false", "False", "FALSE"):
        return False
    if len(tok) >= 2 and tok[0] == tok[-1] and tok[0] in "\"'":
        body = tok[1:-1]
        if tok[0] == "'":
            return body.replace("''", "'")
        return body.replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")
    if re.fullmatch(r"[+-]?\d+", tok):
        return int(tok)
    if re.fullmatch(r"[+-]?(\d+\.\d*|\.\d+)([eE][+-]?\d+)?", tok):
        return float(tok)
    return tok


def _split_key_value(content):
    """Split 'key: value' at the first top-level colon followed by space/EOL."""
    depth = 0
    quote = None
    for i, ch in enumerate(content):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
        elif ch == ":" and depth == 0 and (i + 1 == len(content) or content[i + 1] in " \t"):
            return content[:i].strip(), content[i + 1:].strip()
    return None


def _parse_flow_value(s, i):
    while i < len(s) and s[i] in " \t":
        i += 1
    if i >= len(s):
        raise MiniYamlError("unexpected end of flow value")
    ch = s[i]
    if ch == "{":
        return _parse_flow_map(s, i + 1)
    if ch == "[":
        return _parse_flow_list(s, i + 1)
    if ch in "\"'":
        j = i + 1
        while j < len(s):
            if s[j] == ch and (ch == "'" or s[j - 1] != "\\"):
                break
            j += 1
        if j >= len(s):
            raise MiniYamlError("unterminated quoted scalar in flow")
        return _parse_scalar(s[i:j + 1]), j + 1
    j = i
    while j < len(s) and s[j] not in ",]}:":
        j += 1
    return _parse_scalar(s[i:j]), j


def _parse_flow_map(s, i):
    result = {}
    while True:
        while i < len(s) and s[i] in " \t":
            i += 1
        if i < len(s) and s[i] == "}":
            return result, i + 1
        key, i = _parse_flow_value(s, i)
        while i < len(s) and s[i] in " \t":
            i += 1
        if i >= len(s) or s[i] != ":":
            raise MiniYamlError("expected ':' in flow map")
        val, i = _parse_flow_value(s, i + 1)
        result[key] = val
        while i < len(s) and s[i] in " \t":
            i += 1
        if i < len(s) and s[i] == ",":
            i += 1
            continue
        if i < len(s) and s[i] == "}":
            return result, i + 1
        raise MiniYamlError("expected ',' or '}' in flow map")


def _parse_flow_list(s, i):
    result = []
    while True:
        while i < len(s) and s[i] in " \t":
            i += 1
        if i < len(s) and s[i] == "]":
            return result, i + 1
        val, i = _parse_flow_value(s, i)
        result.append(val)
        while i < len(s) and s[i] in " \t":
            i += 1
        if i < len(s) and s[i] == ",":
            i += 1
            continue
        if i < len(s) and s[i] == "]":
            return result, i + 1
        raise MiniYamlError("expected ',' or ']' in flow list")


def _parse_value(rest):
    if rest.startswith("{") or rest.startswith("["):
        val, i = _parse_flow_value(rest, 0)
        if rest[i:].strip():
            raise MiniYamlError(f"trailing content after flow value: {rest[i:]!r}")
        return val
    return _parse_scalar(rest)


def _parse_map(lines, idx, indent):
    result = {}
    while idx < len(lines) and lines[idx][0] == indent:
        kv = _split_key_value(lines[idx][1])
        if kv is None:
            raise MiniYamlError(f"expected 'key: value': {lines[idx][1]!r}")
        key, rest = kv
        key = _parse_scalar(key) if key[:1] in "\"'" else key.strip()
        if rest == "":
            if idx + 1 < len(lines) and lines[idx + 1][0] > indent:
                val, idx = _parse_block(lines, idx + 1, lines[idx + 1][0])
            else:
                val, idx = None, idx + 1
        else:
            val = _parse_value(rest)
            idx += 1
        result[key] = val
    return result, idx


def _parse_list(lines, idx, indent):
    result = []
    while idx < len(lines) and lines[idx][0] == indent and lines[idx][1].startswith("-") \
            and (lines[idx][1] == "-" or lines[idx][1][1] == " "):
        rest = lines[idx][1][1:].strip()
        if rest == "":
            if idx + 1 < len(lines) and lines[idx + 1][0] > indent:
                val, idx = _parse_block(lines, idx + 1, lines[idx + 1][0])
            else:
                val, idx = None, idx + 1
            result.append(val)
            continue
        if _split_key_value(rest) is not None:
            eff = indent + 2
            sub = [(eff, rest)]
            j = idx + 1
            while j < len(lines) and lines[j][0] > indent:
                sub.append(lines[j])
                j += 1
            val, _ = _parse_map(sub, 0, eff)
            result.append(val)
            idx = j
            continue
        result.append(_parse_value(rest))
        idx += 1
    return result, idx


def _parse_block(lines, idx, indent):
    if lines[idx][1].startswith("-") and (lines[idx][1] == "-" or lines[idx][1][1] == " "):
        return _parse_list(lines, idx, indent)
    return _parse_map(lines, idx, indent)


def mini_yaml_load(text):
    lines = []
    for raw in text.splitlines():
        line = _strip_comment(raw)
        if not line.strip() or line.strip() in ("---", "..."):
            continue
        indent = len(line) - len(line.lstrip(" "))
        lines.append((indent, line.strip()))
    if not lines:
        return None
    value, idx = _parse_block(lines, 0, lines[0][0])
    if idx < len(lines):
        raise MiniYamlError(f"unparsed content near: {lines[idx][1]!r}")
    return value


def load_spec(path):
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text)
    except ImportError:
        return mini_yaml_load(text)


# ------------------------------------------------------------------ checks
def validate(spec):
    errors, warnings = [], []
    if not isinstance(spec, dict):
        return ["spec is not a mapping"], ["cannot reason about a non-mapping spec"]

    for key in REQUIRED:
        if not spec.get(key):
            errors.append(f"missing required field: {key}")

    otype = spec.get("type")
    if otype and otype not in TYPES:
        errors.append(f"type must be one of {sorted(TYPES)}: got {otype!r}")

    raw_expected = spec.get("expected")
    expected: dict = raw_expected if isinstance(raw_expected, dict) else {}

    def has_field(key):
        # type-required fields may live at top level or under expected (per contract)
        return bool(spec.get(key) or expected.get(key))

    for key in TYPE_RULES.get(otype, []):
        if not has_field(key):
            errors.append(f"type {otype!r} requires field: {key}")

    if raw_expected is None:
        errors.append("missing required field: expected")
    elif not isinstance(raw_expected, dict):
        errors.append("expected must be a mapping with kind/expr fields")
    else:
        kind = expected.get("kind")
        if kind not in EXPECTED_KINDS:
            errors.append(f"expected.kind must be one of {sorted(EXPECTED_KINDS)}: got {kind!r}")
        expr = expected.get("expr")
        if kind == "assertion" and not expr:
            errors.append("expected.kind=assertion requires expected.expr")
        if expr and SMOKE_RE.match(str(expr)):
            errors.append("assertion-free smoke oracle: expected.expr only asserts 'no error' / bare 200")

    # anti-pattern: expected values referencing implementation internals
    if INTERNAL_REF_RE.search(str(spec.get("expected", ""))):
        errors.append("expected must not reference implementation-internal symbols (src/, def fn(...))")

    # falsification: required (above); concrete counter-example strengthens it
    fals = str(spec.get("falsification") or "")
    if fals and not re.search(r"\d|'[^']+'|\"[^\"]+\"", fals):
        warnings.append("weak oracle: falsification lacks concrete counter-example values")

    risk = spec.get("risk_tier")
    if risk and risk not in RISK_TIERS:
        errors.append(f"risk_tier must be one of {sorted(RISK_TIERS)}: got {risk!r}")
    status = spec.get("status")
    if status and status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}: got {status!r}")
    if status == "signed" and not spec.get("signed_by"):
        errors.append("status=signed requires signed_by")
    if risk == "high" and status != "signed":
        warnings.append("high-risk oracle pending human signature (gate holds until status=signed)")

    fcm = spec.get("failure_class_map")
    if fcm is not None:
        if not isinstance(fcm, dict):
            errors.append("failure_class_map must be a mapping")
        else:
            for sig, cls in fcm.items():
                if cls not in FAILURE_CLASSES:
                    errors.append(f"failure_class_map[{sig!r}] must be one of {sorted(FAILURE_CLASSES)}: got {cls!r}")

    sampling = spec.get("sampling")
    if isinstance(expected, dict):
        sampling = expected.get("sampling", sampling)
    if isinstance(sampling, dict):
        runs = sampling.get("runs")
        if not isinstance(runs, int) or runs < 1:
            errors.append("sampling.runs must be an integer >= 1")
        agg = sampling.get("aggregation")
        if agg not in AGGREGATIONS:
            errors.append(f"sampling.aggregation must be one of {sorted(AGGREGATIONS)}: got {agg!r}")

    if otype == "derived_baseline":
        expiry = spec.get("expiry")
        if isinstance(expiry, str) and DATE_RE.match(expiry):
            if datetime.date.fromisoformat(expiry) < datetime.date.today():
                warnings.append(f"baseline already expired on {expiry} — refresh or retire")
        elif expiry is not None:
            errors.append("expiry must be YYYY-MM-DD")

    return errors, warnings


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    as_json = "--json" in argv
    if len(args) != 1:
        print(__doc__.strip())
        return 2
    try:
        spec = load_spec(args[0])
    except (OSError, MiniYamlError, ValueError) as exc:
        result = {"verdict": "error", "errors": [f"parse error: {exc}"], "warnings": []}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2

    errors, warnings = validate(spec)
    result = {
        "oracle_id": (spec or {}).get("oracle_id") if isinstance(spec, dict) else None,
        "verdict": "fail" if errors else "pass",
        "errors": errors,
        "warnings": warnings,
    }
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{result['oracle_id'] or args[0]}: {result['verdict'].upper()}")
        for err in errors:
            print(f"  ERROR  {err}")
        for warn in warnings:
            print(f"  WARN   {warn}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
