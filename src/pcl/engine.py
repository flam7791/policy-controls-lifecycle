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


def _d(s: str | None) -> date | None:
    return date.fromisoformat(s) if s else None


def _f(rules, code, obj, detail="", high=False):
    g = rules["findings"][code]
    sev = "high" if high else g["severity"]
    return {"code": code, "severity": sev, "object": obj, "text": f"{g['text']}: {detail}" if detail else g["text"]}


def control_status(c: dict, tests: list[dict], issues: list[dict], rules: dict, as_of: date) -> tuple[dict, list[dict]]:
    mine = sorted((t for t in tests if t["control"] == c["id"] and _d(t["date"]) <= as_of), key=lambda t: t["date"])
    st = {"tests": len(mine), "last_test": mine[-1]["date"] if mine else None,
          "last_result": mine[-1]["result"] if mine else None, "next_test_due": None}
    f = []
    key = bool(c.get("key"))
    if not c.get("owner"):
        f.append(_f(rules, "K2", c["id"]))
    if not c.get("requirements"):
        f.append(_f(rules, "K3", c["id"]))
    if not mine:
        st["status"] = "not tested"
        f.append(_f(rules, "T2", c["id"], "key control" if key else "", high=key))
        return st, f
    due = add_months(_d(mine[-1]["date"]), c["frequency_months"] + rules["test_grace_months"])
    st["next_test_due"] = due.isoformat()
    if mine[-1]["result"] == "fail":
        st["status"] = "ineffective"
        fails = 0
        for t in reversed(mine):
            if t["result"] != "fail":
                break
            fails += 1
        first_fail = mine[-fails]["date"]
        st["consecutive_fails"] = fails
        if key and fails >= 2:
            f.append(_f(rules, "T4", c["id"], f"{fails} failed tests in a row, last on {mine[-1]['date']}"))
        else:
            f.append(_f(rules, "T3", c["id"], f"failed on {mine[-1]['date']}" + ("; key control" if key else ""), high=key))
        raised = [i for i in issues if i["control"] == c["id"] and i["raised_on"] >= first_fail and i["status"] == "open"]
        if not raised:
            f.append(_f(rules, "T5", c["id"], f"test of {mine[-1]['date']}"))
    elif due < as_of:
        st["status"] = "overdue"
        f.append(_f(rules, "T1", c["id"], f"last tested {mine[-1]['date']}, every " + ("month" if c["frequency_months"] == 1 else f"{c['frequency_months']} months")
                    + ("; key control" if key else ""), high=key))
    else:
        st["status"] = "effective"
        st["independently_tested"] = mine[-1]["tested_by"] != "first line"
        if key and not st["independently_tested"]:
            f.append(_f(rules, "T6", c["id"], f"last tested by the first line on {mine[-1]['date']}"))
    return st, f


def assess(fw: dict, tests: list[dict], exceptions: list[dict], attestations: list[dict], issues: list[dict],
           rules: dict, as_of: date) -> dict:
    req_policy = {r["id"]: p["id"] for p in fw["policies"] for r in p.get("requirements", [])}
    controls_by_req = defaultdict(list)
    for c in fw.get("controls", []):
        for r in c.get("requirements", []):
            controls_by_req[r].append(c["id"])

    # Controls.
    ctrl_out, ctrl_findings = {}, defaultdict(list)
    framework_findings = []
    for c in fw.get("controls", []):
        st, f = control_status(c, tests, issues, rules, as_of)
        ctrl_out[c["id"]] = {"id": c["id"], "title": c["title"], "owner": c.get("owner"), "type": c["type"],
                             "automated": bool(c.get("automated")), "key": bool(c.get("key")),
                             "frequency_months": c["frequency_months"], "requirements": c.get("requirements", []), **st,
                             "findings": f}
        pols = {req_policy[r] for r in c.get("requirements", [])}
        if not pols:
            framework_findings += f
        for p in pols:
            ctrl_findings[p] += f

    # Issues.
    issue_out = []
    for i in issues:
        overdue = i["status"] == "open" and _d(i["due_on"]) < as_of
        row = {**i, "overdue": overdue, "days_overdue": (as_of - _d(i["due_on"])).days if overdue else 0}
        issue_out.append(row)
        if overdue:
            c = next((x for x in fw.get("controls", []) if x["id"] == i["control"]), None)
            f = _f(rules, "I1", i["id"], f"control {i['control']}, due {i['due_on']}, {row['days_overdue']} days overdue")
            for r in (c or {}).get("requirements", []):
                ctrl_findings[req_policy[r]].append(f)
                break
            else:
                framework_findings.append(f)

    # Exceptions.
    exc_out, exc_by_req = [], defaultdict(list)
    exc_findings = defaultdict(list)
    for e in exceptions:
        exp = _d(e["expires_on"])
        state = "closed" if e["status"] == "closed" else ("expired, not closed" if exp < as_of else "active")
        row = {**e, "state": state, "days_to_expiry": (exp - as_of).days, "policy": req_policy.get(e["requirement"])}
        exc_out.append(row)
        if e["status"] != "active":
            continue
        exc_by_req[e["requirement"]].append(e)
        p = req_policy.get(e["requirement"])
        if exp < as_of:
            exc_findings[p].append(_f(rules, "E1", e["id"], f"{e['requirement']}, {e['business_unit']}, expired {e['expires_on']}"))
        elif row["days_to_expiry"] <= rules["expiring_within_days"]:
            exc_findings[p].append(_f(rules, "E3", e["id"], f"{e['requirement']}, {e['business_unit']}, expires {e['expires_on']}"))
        if not e["compensating_control"]:
            exc_findings[p].append(_f(rules, "E2", e["id"], f"{e['requirement']}, {e['business_unit']}"))
    for r, es in exc_by_req.items():
        if len(es) >= rules["exceptions_per_requirement_signal"]:
            units = sorted({e["business_unit"] for e in es})
            exc_findings[req_policy.get(r)].append(_f(rules, "E4", r, f"{len(es)} exceptions ({', '.join(units)})"))

    # Attestations.
    att_out, att_findings = [], defaultdict(list)
    for a in attestations:
        raw = 100 * a["attested"] / a["in_scope"]
        pct = round(raw, 1)
        att_out.append({**a, "pct": pct})
        if raw < rules["attestation_target_pct"]:
            att_findings[a["policy"]].append(_f(rules, "A1", a["policy"], f"{a['business_unit']} {pct}%, target "
                                                f"{rules['attestation_target_pct']}%", high=raw < rules["attestation_high_below_pct"]))

    # Policies.
    pol_out, decisions = [], []
    for p in fw["policies"]:
        if p["status"] == "retired":
            continue
        f: list[dict] = []
        row = {"id": p["id"], "title": p["title"], "version": p["version"], "status": p["status"], "owner": p.get("owner"),
               "approver": p.get("approver"), "approved_on": p.get("approved_on"), "review_months": p["review_months"]}
        if not p.get("owner") or not p.get("approver"):
            f.append(_f(rules, "L3", p["id"]))
        if p["status"] == "approved":
            nxt = add_months(_d(p["approved_on"]), p["review_months"])
            row["next_review"] = nxt.isoformat()
            row["review_days_overdue"] = max(0, (as_of - nxt).days)
            if nxt < as_of:
                f.append(_f(rules, "L1", p["id"], f"due {nxt.isoformat()}, {row['review_days_overdue']} days overdue",
                            high=row["review_days_overdue"] > rules["review_overdue_high_days"]))
        else:
            row["next_review"] = None
            tested = [ctrl_out[c] for r in p.get("requirements", []) for c in controls_by_req[r["id"]] if ctrl_out[c]["tests"]]
            if tested:
                f.append(_f(rules, "L2", p["id"], f"version {p['version']}"))
        reqs = []
        for r in p.get("requirements", []):
            cs = controls_by_req[r["id"]]
            eff = [c for c in cs if ctrl_out[c]["status"] == "effective" and ctrl_out[c]["owner"]]
            active_exc = [e["id"] for e in exc_by_req.get(r["id"], [])]
            reqs.append({"id": r["id"], "text": r["text"], "refs": r.get("refs", []), "controls": cs,
                         "effective_controls": eff, "exceptions": active_exc,
                         "coverage": "effective control" if eff else ("no control" if not cs else "no effective control")})
            if not cs:
                f.append(_f(rules, "K1", r["id"]))
        row["requirements"] = reqs
        n = len(reqs)
        row["requirements_with_effective_control"] = sum(1 for r in reqs if r["effective_controls"])
        row["coverage_pct"] = round(100 * row["requirements_with_effective_control"] / n) if n else None
        f += ctrl_findings[p["id"]] + exc_findings[p["id"]] + att_findings[p["id"]]
        f.sort(key=lambda x: SEV[x["severity"]])
        row["findings"] = f
        row["rag"] = "red" if any(x["severity"] == "high" for x in f) else "amber" if any(x["severity"] == "medium" for x in f) else "green"
        row["attestation"] = [a for a in att_out if a["policy"] == p["id"]]
        pol_out.append(row)
        decisions += _decisions(row, rules)

    summary = _summary(pol_out, ctrl_out, exc_out, att_out, issue_out, framework_findings, decisions)
    return {"organisation": fw["organisation"], "as_of": as_of.isoformat(), "rules_version": rules["version"],
            "thresholds": {k: rules[k] for k in ("test_grace_months", "review_overdue_high_days", "attestation_target_pct",
                                                 "attestation_high_below_pct", "expiring_within_days",
                                                 "exceptions_per_requirement_signal")},
            "summary": summary, "decisions_for_council": decisions, "policies": pol_out,
            "controls": list(ctrl_out.values()), "exceptions": exc_out, "attestations": att_out, "issues": issue_out,
            "framework_findings": framework_findings}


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
    allf = [x for p in pols for x in p["findings"]] + fw_findings
    uniq = {(x["code"], x["object"], x["text"]): x for x in allf}.values()
    reqs = [r for p in pols for r in p["requirements"]]
    cs = list(ctrls.values())
    return {
        "policies": len(pols), "by_rag": {k: sum(1 for p in pols if p["rag"] == k) for k in ("red", "amber", "green")},
        "policies_review_overdue": sum(1 for p in pols if p.get("review_days_overdue")),
        "requirements": len(reqs),
        "requirements_with_effective_control": sum(1 for r in reqs if r["effective_controls"]),
        "requirements_without_control": sum(1 for r in reqs if not r["controls"]),
        "controls": len(cs),
        "controls_by_status": {k: sum(1 for c in cs if c["status"] == k) for k in ("effective", "ineffective", "overdue", "not tested")},
        "key_controls": sum(1 for c in cs if c["key"]),
        "key_controls_effective": sum(1 for c in cs if c["key"] and c["status"] == "effective"),
        "key_controls_effective_independently_tested": sum(1 for c in cs if c["key"] and c["status"] == "effective"
                                                           and c.get("independently_tested")),
        "exceptions_active": sum(1 for e in excs if e["state"] == "active"),
        "exceptions_expired_not_closed": sum(1 for e in excs if e["state"] == "expired, not closed"),
        "issues_open": sum(1 for i in issues if i["status"] == "open"),
        "issues_overdue": sum(1 for i in issues if i["overdue"]),
        "attestation_lowest_pct": min((a["pct"] for a in atts), default=None),
        "findings": {k: sum(1 for x in uniq if x["severity"] == k) for k in ("high", "medium", "low")},
        "decisions": len(decisions),
    }
