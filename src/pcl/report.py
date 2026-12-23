"""facts.json for the policy-review agent and control-status.md for people."""
from __future__ import annotations

import json
from pathlib import Path

from . import __version__

STATUS = "PROPOSALS for the Data and AI Governance Council; control status rests on the test log, not a compliance opinion"


def facts(result: dict, sample: bool) -> dict:
    return {"meta": {"tool": "pcl", "version": __version__, "sample_data": sample, "status": STATUS}, **result}


def _table(title: str, columns: list[str], rows) -> list[str]:
    return ["", f"## {title}", "", f"| {' | '.join(columns)} |", "|" + "---|" * len(columns),
            *(f"| {' | '.join(str(x) for x in row)} |" for row in rows)]


def _summary_line(s: dict) -> str:
    cb = s["controls_by_status"]
    return (
        f"**Policies:** {s['policies']} ({s['by_rag']['red']} red, {s['by_rag']['amber']} amber, {s['by_rag']['green']} green; "
        f"{s['policies_review_overdue']} past their review date). **Requirements:** {s['requirements']}, of which "
        f"{s['requirements_with_effective_control']} have an effective control; without any control: {s['requirements_without_control']}. "
        f"**Controls:** {s['controls']} ({cb['effective']} effective, {cb['ineffective']} ineffective, {cb['overdue']} overdue for "
        f"testing, {cb['not tested']} not tested; key controls effective: {s['key_controls_effective']} of {s['key_controls']}, "
        f"of which independently tested: {s['key_controls_effective_independently_tested']}). "
        f"**Exceptions:** {s['exceptions_active']} active, {s['exceptions_expired_not_closed']} expired and not closed. "
        f"**Issues:** {s['issues_open']} open, {s['issues_overdue']} overdue. "
        f"Findings: {s['findings']['high']} high, {s['findings']['medium']} medium, {s['findings']['low']} low.")


def _finding_list(findings: list[dict]) -> str:
    return "; ".join(f"{x['code']} {x['severity']} {x['object']}: {x['text']}" for x in findings)


def _next_review(p: dict) -> str:
    late = f" ({p['review_days_overdue']} days overdue)" if p.get("review_days_overdue") else ""
    return (p["next_review"] or "not approved") + late


def markdown(f: dict) -> str:
    sample = [f"SAMPLE DATA: {f['organisation']}.", ""] if f["meta"]["sample_data"] else []
    out = [f"# Policy and control status, as of {f['as_of']}", "", *sample,
           f"{f['meta']['status']}. Rules version {f['rules_version']}.", "", _summary_line(f["summary"]), "",
           "## Decisions for the council", "",
           *(f"- **{d['item']}** ({d['policy']}; {d['finding']}: {d['reason']}): {'; '.join(d['options'])}."
             for d in f["decisions_for_council"])]
    out += _table("Policies", ["Policy", "Version", "Status", "Owner", "Next review", "Requirements with an effective control", "RAG"],
                  ([f"{p['id']} {p['title']}", p["version"], p["status"], p["owner"] or "-", _next_review(p),
                    f"{p['requirements_with_effective_control']} of {len(p['requirements'])}", p["rag"]] for p in f["policies"]))
    out += _table("Requirements and controls", ["Requirement", "Policy", "Controls", "Coverage", "Exceptions", "References"],
                  ([f"{r['id']} {r['text']}", p["id"], ", ".join(r["controls"]) or "-", r["coverage"],
                    ", ".join(r["exceptions"]) or "-", "; ".join(r["refs"])] for p in f["policies"] for r in p["requirements"]))
    out += _table("Controls", ["Control", "Owner", "Key", "Every (months)", "Last test", "Result", "Status"],
                  ([f"{c['id']} {c['title']}", c["owner"] or "-", "yes" if c["key"] else "no", c["frequency_months"],
                    c["last_test"] or "-", c["last_result"] or "-", c["status"]] for c in f["controls"]))
    out += _table("Exceptions", ["Exception", "Requirement", "Business unit", "Compensating control", "Expires", "State"],
                  ([e["id"], e["requirement"], e["business_unit"], e["compensating_control"] or "none", e["expires_on"], e["state"]]
                   for e in f["exceptions"]))
    out += _table("Attestations", ["Policy", "Business unit", "Period", "Attested", "In scope", "%"],
                  ([a[k] for k in ("policy", "business_unit", "period", "attested", "in_scope", "pct")] for a in f["attestations"]))
    out += ["", "## Findings by policy", ""]
    for p in f["policies"]:
        out += [f"**{p['id']} {p['title']}** ({p['rag']}): {_finding_list(p['findings']) or 'none'}.", ""]
    if f["framework_findings"]:
        out += [f"**Framework:** {_finding_list(f['framework_findings'])}.", ""]
    return "\n".join(out)


def write_all(f: dict, out) -> None:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "facts.json").write_text(json.dumps(f, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "control-status.md").write_text(markdown(f), encoding="utf-8")
