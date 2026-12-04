"""Scoring for null-safe extraction.

Metrics are reported both per field and micro-averaged:

- presence precision/recall/F1  -> did we find the clauses that are there?
- abstention_recall             -> of absent clauses, how many did we correctly null?
- hallucination_rate            -> of absent clauses, how many did we wrongly fill?
- evidence_support_rate         -> of filled clauses, how many quote the document verbatim?
- schema_valid_rate             -> output obeys the task contract?

Abstention and presence must be read together: an all-null model has a perfect
hallucination rate and a useless presence F1.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict

from .schema import validate_output


def extract_json(text):
    """Return the first balanced JSON object in ``text`` or None."""
    if isinstance(text, dict):
        return text
    if not isinstance(text, str):
        return None
    start = text.find("{")
    while start != -1:
        depth, in_str, esc = 0, False, False
        for i in range(start, len(text)):
            ch = text[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        obj = json.loads(text[start : i + 1])
                        if isinstance(obj, dict):
                            return obj
                    except json.JSONDecodeError:
                        pass
                    break
        start = text.find("{", start + 1)
    return None


def norm(text: str) -> str:
    """Normalise for comparison: lowercase, alphanumerics only, single spaces."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", text.casefold())).strip()


def is_supported(span: str, source: str) -> bool:
    n = norm(span)
    return bool(n) and n in norm(source)


def _presence(value) -> bool:
    return value is not None


def span_matches(gold_text: str, pred_text: str) -> bool:
    """Lenient equality: either span contains the other after normalisation."""
    a, b = norm(gold_text), norm(pred_text)
    if not a or not b:
        return False
    return a == b or a in b or b in a


def _span(value) -> str:
    if isinstance(value, dict):
        return value.get("text") or ""
    if isinstance(value, str):
        # Schema-invalid but still a quote; keep evidence scoring honest.
        return value
    return ""


def _div(a: int, b: int) -> float | None:
    return (a / b) if b else None


def _prf(tp: int, fp: int, fn: int) -> dict:
    # Report 0.0 (not None) when one side is genuinely empty, so an all-null
    # model scores 0 F1 instead of "undefined" and cannot hide behind it.
    precision = _div(tp, tp + fp)
    if precision is None:
        precision = 0.0 if fn else None
    recall = _div(tp, tp + fn)
    if recall is None:
        recall = 0.0 if fp else None
    f1 = None
    if precision is not None and recall is not None:
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}


def score_records(records: list[dict], schema: dict) -> dict:
    """Score rows of ``{"gold": {...}, "pred": {...}|str, "source": str}``."""
    fields = list(schema["fields"])
    counts = {f: {"tp": 0, "fp": 0, "fn": 0, "gold_absent": 0, "abstained": 0,
                  "filled": 0, "supported": 0, "both": 0, "match": 0} for f in fields}

    rows = 0
    schema_valid = 0
    detail: list[dict] = []

    for rec in records:
        rows += 1
        gold = rec["gold"]
        pred = rec["pred"]
        if isinstance(pred, str) or pred is None:
            pred = extract_json(pred)
        ok, errors = validate_output(pred, schema) if pred is not None else (False, ["no JSON"])
        schema_valid += int(ok)
        pred = pred if isinstance(pred, dict) else {}
        source = rec.get("source", "")

        row_errors = []
        for f in fields:
            g, p = gold.get(f), pred.get(f)
            g_has, p_has = _presence(g), _presence(p)
            c = counts[f]
            if g_has and p_has:
                c["tp"] += 1
                c["both"] += 1
                if span_matches(_span(g), _span(p)):
                    c["match"] += 1
            elif p_has:
                c["fp"] += 1
            elif g_has:
                c["fn"] += 1
            if not g_has:
                c["gold_absent"] += 1
                if not p_has:
                    c["abstained"] += 1
            if p_has:
                c["filled"] += 1
                if source and is_supported(_span(p), source):
                    c["supported"] += 1
            if g_has != p_has:
                row_errors.append(f)
        detail.append({"valid": ok, "errors": errors, "wrong_presence": row_errors})

    per_field = {f: _prf(c["tp"], c["fp"], c["fn"]) for f, c in counts.items()}
    for f, c in counts.items():
        per_field[f].update({
            "gold_absent": c["gold_absent"],
            "abstention_recall": _div(c["abstained"], c["gold_absent"]),
            "hallucination_rate": _div(c["gold_absent"] - c["abstained"], c["gold_absent"]),
            "evidence_support_rate": _div(c["supported"], c["filled"]),
            "value_match_rate": _div(c["match"], c["both"]),
        })

    tp = sum(c["tp"] for c in counts.values())
    fp = sum(c["fp"] for c in counts.values())
    fn = sum(c["fn"] for c in counts.values())
    gold_absent = sum(c["gold_absent"] for c in counts.values())
    abstained = sum(c["abstained"] for c in counts.values())
    filled = sum(c["filled"] for c in counts.values())
    supported = sum(c["supported"] for c in counts.values())
    both = sum(c["both"] for c in counts.values())
    match = sum(c["match"] for c in counts.values())

    return {
        "rows": rows,
        "schema_valid_rate": _div(schema_valid, rows),
        "micro": _prf(tp, fp, fn),
        "abstention_recall": _div(abstained, gold_absent),
        "hallucination_rate": _div(gold_absent - abstained, gold_absent),
        "evidence_support_rate": _div(supported, filled),
        "value_match_rate": _div(match, both),
        "fields": per_field,
        "detail": detail,
    }


def load_jsonl_pairs(eval_path: str, pred_path: str) -> list[dict]:
    """Join an eval file (id/source/gold) with a predictions file (id/output)."""
    golds = {}
    with open(eval_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                golds[r["id"]] = r
    records = []
    with open(pred_path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            g = golds.get(r["id"])
            if g is None:
                continue
            records.append({
                "id": r["id"],
                "source": g.get("source", ""),
                "gold": g["gold"],
                "pred": r.get("pred", r.get("output")),
            })
    return records
