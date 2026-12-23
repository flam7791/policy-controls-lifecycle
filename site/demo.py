"""What the page about this tool lets a visitor change, and how the answer is worked out."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from pcl.engine import assess
from pcl.io import load_attestations, load_exceptions, load_issues, load_json, load_rules, load_tests

REPO = "policy-controls-lifecycle"
FILES = ["src", "config", "examples/northwind"]
ABOUT = "Three AI policies, eight controls, and the November tests that show which rules hold and which only exist on paper."
CONTROLS_TITLE = "Which controls passed in November?"
CASE = Path(__file__).resolve().parents[1] / "examples/northwind"
FRAMEWORK, TESTS = load_json(CASE / "framework.json"), load_tests(CASE / "tests.csv")
EXCEPTIONS, ATTESTATIONS = load_exceptions(CASE / "exceptions.csv"), load_attestations(CASE / "attestations.csv")
ISSUES, RULES, AS_OF = load_issues(CASE / "issues.csv"), load_rules(), date(2026, 11, 30)
NOVEMBER = {t["control"]: t["result"] == "pass" for t in TESTS if t["date"] == AS_OF.isoformat()}
SOURCE = {"C01": "Chapter 5 found a system with no owner.", "C02": "Chapter 4 found a use that looks prohibited.",
          "C03": "Chapter 4 found recruiters below 80%.", "C04": "Chapter 5 found a model nobody independent has checked.",
          "C05": "Chapter 5 found an agent acting alone.", "C06": "Chapter 1's ledger matches the usage log.",
          "C07": "Chapter 3 found every scaled use signed off.", "C08": "Chapter 3 found no pilot past six months."}
LABEL = {"C01": "Every AI system has an owner", "C02": "No use is prohibited", "C03": "Staff are trained", "C04": "Material models are validated",
         "C05": "Agents ask before acting", "C06": "All model calls use the gateway", "C07": "Finance signs off scaled uses",
         "C08": "Pilots end within six months"}
STATE = dict(NOVEMBER)
CONTROLS = [{"name": c, "type": "toggle", "label": LABEL[c], "hint": SOURCE[c]} for c in sorted(NOVEMBER)]
RAG = {"red": "bad", "amber": "warn", "green": "good"}
STATUS = {"effective": "good", "ineffective": "bad", "overdue": "warn", "not tested": "warn"}


def view(state: dict) -> dict:
    tests = [{**t, "result": "pass" if state[t["control"]] else "fail"} if t["date"] == AS_OF.isoformat() else t for t in TESTS]
    result = assess(FRAMEWORK, tests, EXCEPTIONS, ATTESTATIONS, ISSUES, RULES, AS_OF)
    s = result["summary"]
    working, decisions = s["controls_by_status"]["effective"], result["decisions_for_council"]
    tone = "good" if working == s["controls"] and not decisions else "warn" if working > s["controls"] / 2 else "bad"
    blocks: list[dict] = [{"type": "verdict", "tone": tone, "title": f"{working} of {s['controls']} controls work",
                           "text": f"{s['requirements_with_effective_control']} of {s['requirements']} rules have a control that holds. "
                                   f"{len(decisions)} decision{'' if len(decisions) == 1 else 's'} for the council."}]
    if decisions:
        names = {c["id"]: c["title"] for c in result["controls"]} | {p["id"]: p["title"] for p in result["policies"]}
        blocks.append({"type": "table", "title": "Decisions for the council", "columns": [{"text": "About"}, {"text": "Why"}, {"text": "Options"}],
                       "rows": [{"cells": [names.get(d["item"], d["item"]), d["reason"][0].upper() + d["reason"][1:], "; or ".join(d["options"])]}
                                for d in decisions]})
    rows = []
    for p in result["policies"]:
        for i, r in enumerate(p["requirements"]):
            control = next(c for c in result["controls"] if c["id"] == r["controls"][0])
            rows.append({"cells": [{"text": p["title"], "sub": p["rag"]} if i == 0 else "", r["text"],
                                   {"text": control["status"], "tone": STATUS[control["status"]]}]})
    blocks.append({"type": "table", "title": "Rule by rule", "columns": [{"text": "Policy"}, {"text": "What it says"}, {"text": "Its control"}],
                   "rows": rows})
    failed = s["controls_by_status"]["ineffective"]
    if state == STATE:
        answer = (f"{failed} of the group's {s['controls']} AI controls failed in November. Nobody typed that in: each test reads the results "
                  "of the other chapters, so a rule on paper meets what is really happening.")
    else:
        answer = f"With your answers, {failed or 'none'} of the {s['controls']} controls {'fails' if failed == 1 else 'fail'}."
        answer += " A control that fails twice in a row, or fails with nobody assigned to fix it, goes to the council." if decisions else ""
    return {"answer": answer, "blocks": blocks}
