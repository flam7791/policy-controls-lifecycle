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


def _positive_int(x) -> bool:
    return isinstance(x, int) and x > 0


def _check_policy(n: int, p: dict, seen: set, requirements: set) -> list[str]:
    missing = [f for f in ("id", "title", "version", "status") if not p.get(f)]
    if missing:
        return [f"policy {n}: missing {', '.join(missing)}"]
    pid, out = p["id"], []
    if pid in seen:
        out.append(f"policy {n}: duplicate id")
    seen.add(pid)
    if p["status"] not in POLICY_STATUS:
        out.append(f"{pid}: status must be one of {', '.join(POLICY_STATUS)}")
    if p["status"] == "approved" and not (p.get("approved_on") and DATE.match(str(p["approved_on"]))):
        out.append(f"{pid}: an approved policy needs approved_on as YYYY-MM-DD")
    if not _positive_int(p.get("review_months")):
        out.append(f"{pid}: review_months must be a positive whole number")
    for r in p.get("requirements", []):
        if not r.get("id") or not r.get("text"):
            out.append(f"{pid}: a requirement needs an id and a text")
            continue
        if r["id"] in requirements:
            out.append(f"{pid}: duplicate requirement id {r['id']}")
        requirements.add(r["id"])
    return out


def _check_control(n: int, c: dict, seen: set, requirements: set) -> list[str]:
    if not c.get("id") or not c.get("title"):
        return [f"control {n}: missing id or title"]
    cid, out = c["id"], []
    if cid in seen:
        out.append(f"control {n}: duplicate id")
    seen.add(cid)
    if c.get("type") not in CONTROL_TYPES:
        out.append(f"{cid}: type must be preventive or detective")
    if not _positive_int(c.get("frequency_months")):
        out.append(f"{cid}: frequency_months must be a positive whole number")
    return out + [f"{cid}: maps to a requirement that does not exist" for r in c.get("requirements", []) if r not in requirements]


def validate_framework(fw: dict) -> list[str]:
    """Problems that stop the run. Messages name IDs and fields; they never quote free text."""
    policies = fw.get("policies")
    if not isinstance(policies, list) or not policies:
        return ["framework has no policies"]
    out: list[str] = []
    seen_policies: set = set()
    seen_controls: set = set()
    requirements: set = set()
    for n, p in enumerate(policies, 1):
        out += _check_policy(n, p, seen_policies, requirements)
    for n, c in enumerate(fw.get("controls", []), 1):
        out += _check_control(n, c, seen_controls, requirements)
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
