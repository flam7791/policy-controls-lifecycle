"""facts.json for the policy-review agent and control-status.md for people."""
from __future__ import annotations

import json
from pathlib import Path

from . import __version__

STATUS = "PROPOSALS for the Data and AI Governance Council; control status rests on the test log, not a compliance opinion"


def facts(result: dict, sample: bool) -> dict:
    return {"meta": {"tool": "pcl", "version": __version__, "sample_data": sample, "status": STATUS}, **result}


def markdown(f: dict) -> str:
    s = f["summary"]
    cb = s["controls_by_status"]
    out = [f"# Policy and control status, as of {f['as_of']}", ""]
    if f["meta"]["sample_data"]:
        out += [f"SAMPLE DATA: {f['organisation']}.", ""]
    out += [f"{f['meta']['status']}. Rules version {f['rules_version']}.", "",
            f"**Policies:** {s['policies']} ({s['by_rag']['red']} red, {s['by_rag']['amber']} amber, {s['by_rag']['green']} green; "
            f"{s['policies_review_overdue']} past their review date). **Requirements:** {s['requirements']}, of which "
            f"{s['requirements_with_effective_control']} have an effective control; without any control: {s['requirements_without_control']}. "
            f"**Controls:** {s['controls']} ({cb['effective']} effective, {cb['ineffective']} ineffective, {cb['overdue']} overdue for testing, "
            f"{cb['not tested']} not tested; key controls effective: {s['key_controls_effective']} of {s['key_controls']}, of which independently tested: {s['key_controls_effective_independently_tested']}). "
            f"**Exceptions:** {s['exceptions_active']} active, {s['exceptions_expired_not_closed']} expired and not closed. "
            f"**Issues:** {s['issues_open']} open, {s['issues_overdue']} overdue. "
            f"Findings: {s['findings']['high']} high, {s['findings']['medium']} medium, {s['findings']['low']} low.", "",
            "## Decisions for the council", ""]
    for d in f["decisions_for_council"]:
        out.append(f"- **{d['item']}** ({d['policy']}; {d['finding']}: {d['reason']}): " + "; ".join(d["options"]) + ".")
    out += ["", "## Policies", "", "| Policy | Version | Status | Owner | Next review | Requirements with an effective control | RAG |",
            "|---|---|---|---|---|---|---|"]
    for p in f["policies"]:
        nr = p["next_review"] or "not approved"
        if p.get("review_days_overdue"):
            nr += f" ({p['review_days_overdue']} days overdue)"
        out.append(f"| {p['id']} {p['title']} | {p['version']} | {p['status']} | {p['owner'] or '-'} | {nr} | "
                   f"{p['requirements_with_effective_control']} of {len(p['requirements'])} | {p['rag']} |")
    out += ["", "## Requirements and controls", "", "| Requirement | Policy | Controls | Coverage | Exceptions | References |", "|---|---|---|---|---|---|"]
    for p in f["policies"]:
        for r in p["requirements"]:
            out.append(f"| {r['id']} {r['text']} | {p['id']} | {', '.join(r['controls']) or '-'} | {r['coverage']} | "
                       f"{', '.join(r['exceptions']) or '-'} | {'; '.join(r['refs'])} |")
    out += ["", "## Controls", "", "| Control | Owner | Key | Every (months) | Last test | Result | Status |", "|---|---|---|---|---|---|---|"]
    for c in f["controls"]:
        out.append(f"| {c['id']} {c['title']} | {c['owner'] or '-'} | {'yes' if c['key'] else 'no'} | {c['frequency_months']} | "
                   f"{c['last_test'] or '-'} | {c['last_result'] or '-'} | {c['status']} |")
    out += ["", "## Exceptions", "", "| Exception | Requirement | Business unit | Compensating control | Expires | State |", "|---|---|---|---|---|---|"]
    for e in f["exceptions"]:
        out.append(f"| {e['id']} | {e['requirement']} | {e['business_unit']} | {e['compensating_control'] or 'none'} | {e['expires_on']} | {e['state']} |")
    out += ["", "## Attestations", "", "| Policy | Business unit | Period | Attested | In scope | % |", "|---|---|---|---|---|---|"]
    for a in f["attestations"]:
        out.append(f"| {a['policy']} | {a['business_unit']} | {a['period']} | {a['attested']} | {a['in_scope']} | {a['pct']} |")
    out += ["", "## Findings by policy", ""]
    for p in f["policies"]:
        out.append(f"**{p['id']} {p['title']}** ({p['rag']}): " + ("; ".join(f"{x['code']} {x['severity']} {x['object']}: {x['text']}" for x in p["findings"]) or "none") + ".")
        out.append("")
    if f["framework_findings"]:
        out.append("**Framework:** " + "; ".join(f"{x['code']} {x['severity']} {x['object']}: {x['text']}" for x in f["framework_findings"]) + ".")
        out.append("")
    return "\n".join(out)


def write_all(f: dict, out) -> None:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "facts.json").write_text(json.dumps(f, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "control-status.md").write_text(markdown(f), encoding="utf-8")
