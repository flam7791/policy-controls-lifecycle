"""Load the rules and the five inputs (framework, tests, exceptions, attestations, issues) and validate them."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "rules.json"

POLICY_STATUS = ("draft", "approved", "retired")
CONTROL_TYPES = ("preventive", "detective")
RESULTS = ("pass", "fail")
TESTERS = ("first line", "second line", "internal audit", "external")
DATE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")


class InputError(ValueError):
    pass


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_rules(path=CONFIG):
    return load_json(path)


def validate_framework(fw: dict) -> list[str]:
    """Problems that stop the run. Messages name IDs and fields; they never quote free text."""
    out: list[str] = []
    pols = fw.get("policies")
    if not isinstance(pols, list) or not pols:
        return ["framework has no policies"]
    seen_p, seen_r = set(), set()
    for i, p in enumerate(pols, 1):
        missing = [f for f in ("id", "title", "version", "status") if not p.get(f)]
        if missing:
            out.append(f"policy {i}: missing {', '.join(missing)}")
            continue
        if p["id"] in seen_p:
            out.append(f"policy {i}: duplicate id")
        seen_p.add(p["id"])
        if p["status"] not in POLICY_STATUS:
            out.append(f"{p['id']}: status must be one of {', '.join(POLICY_STATUS)}")
        if p["status"] == "approved" and not (p.get("approved_on") and DATE.match(str(p["approved_on"]))):
            out.append(f"{p['id']}: an approved policy needs approved_on as YYYY-MM-DD")
        if not isinstance(p.get("review_months"), int) or p["review_months"] <= 0:
            out.append(f"{p['id']}: review_months must be a positive whole number")
        for r in p.get("requirements", []):
            if not r.get("id") or not r.get("text"):
                out.append(f"{p['id']}: a requirement needs an id and a text")
                continue
            if r["id"] in seen_r:
                out.append(f"{p['id']}: duplicate requirement id {r['id']}")
            seen_r.add(r["id"])
    seen_c = set()
    for i, c in enumerate(fw.get("controls", []), 1):
        if not c.get("id") or not c.get("title"):
            out.append(f"control {i}: missing id or title")
            continue
        if c["id"] in seen_c:
            out.append(f"control {i}: duplicate id")
        seen_c.add(c["id"])
        if c.get("type") not in CONTROL_TYPES:
            out.append(f"{c['id']}: type must be preventive or detective")
        if not isinstance(c.get("frequency_months"), int) or c["frequency_months"] <= 0:
            out.append(f"{c['id']}: frequency_months must be a positive whole number")
        for r in c.get("requirements", []):
            if r not in seen_r:
                out.append(f"{c['id']}: maps to a requirement that does not exist")
    return out


def _rows(path, need: set, label: str):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if not need <= set(reader.fieldnames or []):
            raise InputError(f"{label} file needs columns {', '.join(sorted(need))}")
        for n, r in enumerate(reader, 2):
            yield n, {k: (v or "").strip() for k, v in r.items()}


def _date(v, n, label, field, optional=False):
    if optional and not v:
        return None
    if not DATE.match(v):
        raise InputError(f"{label} line {n}: {field} must be YYYY-MM-DD")
    return v


def load_tests(path) -> list[dict]:
    out = []
    for n, r in _rows(path, {"date", "control", "result", "tested_by"}, "tests"):
        if r["result"] not in RESULTS:
            raise InputError(f"tests line {n}: result must be pass or fail")
        if r["tested_by"] not in TESTERS:
            raise InputError(f"tests line {n}: tested_by must be one of {', '.join(TESTERS)}")
        out.append({"date": _date(r["date"], n, "tests", "date"), "control": r["control"], "result": r["result"],
                    "tested_by": r["tested_by"]})
    return out


def load_exceptions(path) -> list[dict]:
    out = []
    for n, r in _rows(path, {"id", "requirement", "business_unit", "compensating_control", "approved_on", "expires_on", "status"},
                      "exceptions"):
        if r["status"] not in ("active", "closed"):
            raise InputError(f"exceptions line {n}: status must be active or closed")
        out.append({"id": r["id"], "requirement": r["requirement"], "business_unit": r["business_unit"],
                    "reason": r.get("reason", ""), "compensating_control": r["compensating_control"] or None,
                    "approved_by": r.get("approved_by") or None,
                    "approved_on": _date(r["approved_on"], n, "exceptions", "approved_on"),
                    "expires_on": _date(r["expires_on"], n, "exceptions", "expires_on"), "status": r["status"]})
    return out


def load_attestations(path) -> list[dict]:
    out = []
    for n, r in _rows(path, {"policy", "business_unit", "period", "in_scope", "attested"}, "attestations"):
        try:
            scope, done = int(r["in_scope"]), int(r["attested"])
        except ValueError:
            raise InputError(f"attestations line {n}: in_scope and attested must be whole numbers") from None
        if scope <= 0 or not 0 <= done <= scope:
            raise InputError(f"attestations line {n}: attested must be between 0 and in_scope")
        out.append({"policy": r["policy"], "business_unit": r["business_unit"], "period": r["period"],
                    "in_scope": scope, "attested": done})
    return out


def load_issues(path) -> list[dict]:
    out = []
    for n, r in _rows(path, {"id", "control", "raised_on", "due_on", "status"}, "issues"):
        if r["status"] not in ("open", "closed"):
            raise InputError(f"issues line {n}: status must be open or closed")
        out.append({"id": r["id"], "control": r["control"], "raised_on": _date(r["raised_on"], n, "issues", "raised_on"),
                    "due_on": _date(r["due_on"], n, "issues", "due_on"), "owner": r.get("owner") or None,
                    "status": r["status"], "closed_on": _date(r.get("closed_on", ""), n, "issues", "closed_on", optional=True)})
    return out
