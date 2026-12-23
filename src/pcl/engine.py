"""Check a data and AI governance framework: policy lifecycle, requirement coverage, control testing,
exceptions and attestations; list the decisions for the governance council.

The code proposes and the council decides. It never concludes that the organisation "complies" with
a policy: it reports which requirements have an effective control, on the evidence in the test log,
and which do not.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date

SEV = {"high": 0, "medium": 1, "low": 2}


def add_months(d: date, n: int) -> date:
    m = d.month - 1 + n
    y, m = d.year + m // 12, m % 12 + 1
    last = [31, 29 if y % 4 == 0 and (y % 100 or y % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return date(y, m, min(d.day, last))


def _f(rules, code, obj, detail="", high=False):
    g = rules["findings"][code]
    sev = "high" if high else g["severity"]
    return {"code": code, "severity": sev, "object": obj, "text": f"{g['text']}: {detail}" if detail else g["text"]}


def _failed_control(c: dict, mine: list[dict], issues: list[dict], rules: dict) -> tuple[dict, list[dict]]:
    """How long a control has been failing, and whether anyone raised an issue for it."""
    last, key = mine[-1], bool(c.get("key"))
    fails = next((n for n, t in enumerate(reversed(mine)) if t["result"] != "fail"), len(mine))
    if key and fails >= 2:
        f = [_f(rules, "T4", c["id"], f"{fails} failed tests in a row, last on {last['date']}")]
    else:
        f = [_f(rules, "T3", c["id"], f"failed on {last['date']}" + ("; key control" if key else ""), high=key)]
    first_fail = mine[-fails]["date"]
    if not any(i["control"] == c["id"] and i["raised_on"] >= first_fail and i["status"] == "open" for i in issues):
        f.append(_f(rules, "T5", c["id"], f"test of {last['date']}"))
    return {"status": "ineffective", "consecutive_fails": fails}, f


def control_status(c: dict, tests: list[dict], issues: list[dict], rules: dict, as_of: date) -> tuple[dict, list[dict]]:
    mine = sorted((t for t in tests if t["control"] == c["id"] and date.fromisoformat(t["date"]) <= as_of), key=lambda t: t["date"])
    key = bool(c.get("key"))
    f = [_f(rules, code, c["id"]) for code, field in (("K2", "owner"), ("K3", "requirements")) if not c.get(field)]
    if not mine:
        f.append(_f(rules, "T2", c["id"], "key control" if key else "", high=key))
        return {"tests": 0, "last_test": None, "last_result": None, "next_test_due": None, "status": "not tested"}, f
    last = mine[-1]
    due = add_months(date.fromisoformat(last["date"]), c["frequency_months"] + rules["test_grace_months"])
    st = {"tests": len(mine), "last_test": last["date"], "last_result": last["result"], "next_test_due": due.isoformat()}
    if last["result"] == "fail":
        failed, found = _failed_control(c, mine, issues, rules)
        return {**st, **failed}, f + found
    if due < as_of:
        every = "month" if c["frequency_months"] == 1 else f"{c['frequency_months']} months"
        f.append(_f(rules, "T1", c["id"], f"last tested {last['date']}, every {every}" + ("; key control" if key else ""), high=key))
        return {**st, "status": "overdue"}, f
    independent = last["tested_by"] != "first line"
    if key and not independent:
        f.append(_f(rules, "T6", c["id"], f"last tested by the first line on {last['date']}"))
    return {**st, "status": "effective", "independently_tested": independent}, f


class Findings:
    """Findings collected per policy, plus those that belong to no policy."""

    def __init__(self, framework: dict):
        self.policy_of = {r["id"]: p["id"] for p in framework["policies"] for r in p.get("requirements", [])}
        self.controls: dict = defaultdict(list)
        self.exceptions: dict = defaultdict(list)
        self.attestations: dict = defaultdict(list)
        self.framework: list[dict] = []

    def for_policy(self, pid: str) -> list[dict]:
        return self.controls[pid] + self.exceptions[pid] + self.attestations[pid]


def _assess_controls(fw: dict, tests: list[dict], issues: list[dict], rules: dict, as_of: date, found: Findings) -> dict:
    out = {}
    for c in fw.get("controls", []):
        st, f = control_status(c, tests, issues, rules, as_of)
        requirements = c.get("requirements", [])
        out[c["id"]] = {"id": c["id"], "title": c["title"], "owner": c.get("owner"), "type": c["type"],
                        "automated": bool(c.get("automated")), "key": bool(c.get("key")),
                        "frequency_months": c["frequency_months"], "requirements": requirements, **st, "findings": f}
        for pid in {found.policy_of[r] for r in requirements}:
            found.controls[pid] += f
        if not requirements:
            found.framework += f
    return out


def _assess_issues(issues: list[dict], controls: dict, rules: dict, as_of: date, found: Findings) -> list[dict]:
    out = []
    for i in issues:
        due = date.fromisoformat(i["due_on"])
        overdue = i["status"] == "open" and due < as_of
        row = {**i, "overdue": overdue, "days_overdue": (as_of - due).days if overdue else 0}
        out.append(row)
        if overdue:
            f = _f(rules, "I1", i["id"], f"control {i['control']}, due {i['due_on']}, {row['days_overdue']} days overdue")
            requirements = controls.get(i["control"], {}).get("requirements", [])
            target = found.controls[found.policy_of[requirements[0]]] if requirements else found.framework
            target.append(f)
    return out


def _exception_findings(e: dict, days_left: int, rules: dict) -> list[dict]:
    where, f = f"{e['requirement']}, {e['business_unit']}", []
    if days_left < 0:
        f.append(_f(rules, "E1", e["id"], f"{where}, expired {e['expires_on']}"))
    elif days_left <= rules["expiring_within_days"]:
        f.append(_f(rules, "E3", e["id"], f"{where}, expires {e['expires_on']}"))
    if not e["compensating_control"]:
        f.append(_f(rules, "E2", e["id"], where))
    return f


def _assess_exceptions(exceptions: list[dict], rules: dict, as_of: date, found: Findings) -> tuple[list[dict], dict]:
    """Every exception with its state, and the active ones by requirement."""
    out, by_req = [], defaultdict(list)
    for e in exceptions:
        days_left = (date.fromisoformat(e["expires_on"]) - as_of).days
        pid = found.policy_of.get(e["requirement"])
        state = "closed" if e["status"] == "closed" else "expired, not closed" if days_left < 0 else "active"
        out.append({**e, "state": state, "days_to_expiry": days_left, "policy": pid})
        if e["status"] == "active":
            by_req[e["requirement"]].append(e)
            found.exceptions[pid] += _exception_findings(e, days_left, rules)
    for r, es in by_req.items():
        if len(es) >= rules["exceptions_per_requirement_signal"]:
            units = ", ".join(sorted({e["business_unit"] for e in es}))
            found.exceptions[found.policy_of.get(r)].append(_f(rules, "E4", r, f"{len(es)} exceptions ({units})"))
    return out, by_req


def _assess_attestations(attestations: list[dict], rules: dict, found: Findings) -> list[dict]:
    out, target = [], rules["attestation_target_pct"]
    for a in attestations:
        raw = 100 * a["attested"] / a["in_scope"]
        pct = round(raw, 1)
        out.append({**a, "pct": pct})
        if raw < target:
            found.attestations[a["policy"]].append(_f(rules, "A1", a["policy"], f"{a['business_unit']} {pct}%, target {target}%",
                                                      high=raw < rules["attestation_high_below_pct"]))
    return out


def _lifecycle(p: dict, controls_tested: bool, rules: dict, as_of: date) -> tuple[dict, list[dict]]:
    """Ownership, review date, and a draft that is already being tested as if it were in force."""
    row = {"id": p["id"], "title": p["title"], "version": p["version"], "status": p["status"], "owner": p.get("owner"),
           "approver": p.get("approver"), "approved_on": p.get("approved_on"), "review_months": p["review_months"]}
    f = [] if p.get("owner") and p.get("approver") else [_f(rules, "L3", p["id"])]
    if p["status"] != "approved":
        row["next_review"] = None
        return row, f + ([_f(rules, "L2", p["id"], f"version {p['version']}")] if controls_tested else [])
    due = add_months(date.fromisoformat(p["approved_on"]), p["review_months"])
    late = max(0, (as_of - due).days)
    row.update(next_review=due.isoformat(), review_days_overdue=late)
    if late:
        f.append(_f(rules, "L1", p["id"], f"due {due.isoformat()}, {late} days overdue", high=late > rules["review_overdue_high_days"]))
    return row, f


def _requirement(r: dict, mapped: list[dict], exceptions: list[dict]) -> dict:
    effective = [c["id"] for c in mapped if c["status"] == "effective" and c["owner"]]
    return {"id": r["id"], "text": r["text"], "refs": r.get("refs", []), "controls": [c["id"] for c in mapped],
            "effective_controls": effective, "exceptions": [e["id"] for e in exceptions],
            "coverage": "effective control" if effective else "no effective control" if mapped else "no control"}


def _assess_policy(p: dict, controls: dict, active_exceptions: dict, attestations: list[dict], rules: dict, as_of: date,
                   found: Findings) -> dict:
    mapped = {r["id"]: [c for c in controls.values() for x in c["requirements"] if x == r["id"]] for r in p.get("requirements", [])}
    row, f = _lifecycle(p, any(c["tests"] for cs in mapped.values() for c in cs), rules, as_of)
    reqs = [_requirement(r, mapped[r["id"]], active_exceptions.get(r["id"], [])) for r in p.get("requirements", [])]
    f += [_f(rules, "K1", r["id"]) for r in reqs if not r["controls"]]
    covered = sum(1 for r in reqs if r["effective_controls"])
    f = sorted(f + found.for_policy(p["id"]), key=lambda x: SEV[x["severity"]])
    severities = {x["severity"] for x in f}
    row.update(requirements=reqs, requirements_with_effective_control=covered,
               coverage_pct=round(100 * covered / len(reqs)) if reqs else None, findings=f,
               rag="red" if "high" in severities else "amber" if "medium" in severities else "green",
               attestation=[a for a in attestations if a["policy"] == p["id"]])
    return row


def assess(fw: dict, tests: list[dict], exceptions: list[dict], attestations: list[dict], issues: list[dict],
           rules: dict, as_of: date) -> dict:
    found = Findings(fw)
    controls = _assess_controls(fw, tests, issues, rules, as_of, found)
    issue_rows = _assess_issues(issues, controls, rules, as_of, found)
    exception_rows, active = _assess_exceptions(exceptions, rules, as_of, found)
    attestation_rows = _assess_attestations(attestations, rules, found)
    policies = [_assess_policy(p, controls, active, attestation_rows, rules, as_of, found)
                for p in fw["policies"] if p["status"] != "retired"]
    decisions = [d for p in policies for d in _decisions(p, rules)]
    return {"organisation": fw["organisation"], "as_of": as_of.isoformat(), "rules_version": rules["version"],
            "thresholds": {k: rules[k] for k in ("test_grace_months", "review_overdue_high_days", "attestation_target_pct",
                                                 "attestation_high_below_pct", "expiring_within_days",
                                                 "exceptions_per_requirement_signal")},
            "summary": _summary(policies, controls, exception_rows, attestation_rows, issue_rows, found.framework, decisions),
            "decisions_for_council": decisions, "policies": policies,
            "controls": list(controls.values()), "exceptions": exception_rows, "attestations": attestation_rows,
            "issues": issue_rows, "framework_findings": found.framework}


KIND = {"L3": "ownership", "L1": "review", "T4": "control", "K1": "coverage", "T5": "issue", "E1": "exception",
        "E4": "requirement", "A1": "attestation", "T3": "control", "T2": "testing", "T1": "testing"}
ORDER = ["L3", "L1", "K1", "T4", "T5", "T3", "T2", "T1", "E1", "E4", "A1"]


def _decisions(p: dict, rules: dict) -> list[dict]:
    """One decision per object with a high finding (and one per requirement with several exceptions)."""
    out, seen = [], set()
    cand = [x for x in p["findings"] if x["severity"] == "high" or x["code"] == "E4"]
    cand.sort(key=lambda x: ORDER.index(x["code"]) if x["code"] in ORDER else 99)
    for x in cand:
        if x["object"] in seen or x["code"] not in KIND:
            continue
        seen.add(x["object"])
        out.append({"item": x["object"], "policy": p["id"], "kind": KIND[x["code"]], "finding": x["code"],
                    "reason": x["text"], "options": list(rules["options"][KIND[x["code"]]])})
    return out


def _summary(pols, ctrls, excs, atts, issues, fw_findings, decisions) -> dict:
    unique = {(x["code"], x["object"], x["text"]): x["severity"] for x in [y for p in pols for y in p["findings"]] + fw_findings}
    severities = list(unique.values())
    reqs = [r for p in pols for r in p["requirements"]]
    controls = [c["status"] for c in ctrls.values()]
    key = [c for c in ctrls.values() if c["key"]]
    key_effective = [c for c in key if c["status"] == "effective"]
    colours = [p["rag"] for p in pols]
    states = [e["state"] for e in excs]
    return {
        "policies": len(pols), "by_rag": {k: colours.count(k) for k in ("red", "amber", "green")},
        "policies_review_overdue": sum(1 for p in pols if p.get("review_days_overdue")),
        "requirements": len(reqs),
        "requirements_with_effective_control": sum(1 for r in reqs if r["effective_controls"]),
        "requirements_without_control": sum(1 for r in reqs if not r["controls"]),
        "controls": len(controls),
        "controls_by_status": {k: controls.count(k) for k in ("effective", "ineffective", "overdue", "not tested")},
        "key_controls": len(key), "key_controls_effective": len(key_effective),
        "key_controls_effective_independently_tested": sum(1 for c in key_effective if c.get("independently_tested")),
        "exceptions_active": states.count("active"), "exceptions_expired_not_closed": states.count("expired, not closed"),
        "issues_open": sum(1 for i in issues if i["status"] == "open"), "issues_overdue": sum(1 for i in issues if i["overdue"]),
        "attestation_lowest_pct": min((a["pct"] for a in atts), default=None),
        "findings": {k: severities.count(k) for k in ("high", "medium", "low")},
        "decisions": len(decisions),
    }
