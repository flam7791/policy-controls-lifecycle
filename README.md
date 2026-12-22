# policy-controls-lifecycle

[![checks](https://github.com/flam7791/policy-controls-lifecycle/actions/workflows/checks.yml/badge.svg)](https://github.com/flam7791/policy-controls-lifecycle/actions/workflows/checks.yml) [![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

**A data and AI governance framework that runs on evidence. Each policy and its review cycle, each requirement and the controls behind it, each control's test results, every exception with its expiry, and attestation by business unit, all checked in one run. The governance council gets its decisions with their options, and an agent drafts the council paper without ever calling anything "compliant".**

> **Resumen en español.** Un marco de gobierno del dato y de la IA que funciona con evidencias. Revisa en una sola ejecución el ciclo de vida de cada política, qué requisitos tienen un control eficaz según el registro de pruebas, los controles clave que fallan o no se prueban de forma independiente, las excepciones caducadas que siguen abiertas o que se acumulan sobre un mismo requisito, y la atestación por unidad de negocio. Propone al comité de gobierno sus decisiones con las opciones, y un agente de Claude redacta el documento del comité sin afirmar nunca que algo «cumple».

![Policy status and decisions for the governance council, sample data](docs/img/example-output.png)

*Rendered from the committed example output, synthetic data; see the [full control-status report](reports/example/control-status.md).*

## The problem

Policies are approved and then drift. The review date passes and nobody notices. A requirement is approved but never gets a control. A key reconciliation fails twice and no issue is raised. An exception expires in July and is still open in the register in November. One business unit's attestation stalls at 84%. The status lives in four trackers, so the council discusses anecdotes, and papers say "compliant" with nothing behind them, which is the first thing internal audit finds. This MVP puts the policy library, the control library, the test log, the exceptions and the attestations in one run and reports what the evidence shows.

> Independent portfolio project. Northwind Group is fictional and every data row is synthetic. Reference mappings (DAMA-DMBOK, GDPR, EU AI Act, ISO/IEC 42001, model risk management practice) are labels to help a reader find the source, not an assessment against them, and some are deliberately broad.

## What it does

```mermaid
flowchart LR
  P[Policies and requirements] --> L[Lifecycle: review dates, drafts, owners]
  C[Control library] --> K[Coverage: requirement to control]
  T[Test log] --> S[Control status: effective, ineffective, overdue, not tested]
  I[Issues] --> S
  E[Exceptions] --> X[Expired and not closed, no compensating control, piling up]
  A[Attestations] --> Y[Completion by business unit]
  L --> R[facts.json + control-status.md]
  K --> R
  S --> R
  X --> R
  Y --> R
  R --> G[policy-review agent drafts the council paper]
  G --> D{{Governance council decides}}
```

1. **Lifecycle.** Every policy has an owner, an approver and a review cycle. A review overdue by more than 90 days is high. A draft standard whose requirements are already being tested is flagged, because nobody has approved those rules.
2. **Coverage.** Every requirement maps to at least one control, and it counts as covered only if one of those controls is effective and has an owner. Controls with no owner or no requirement are flagged.
3. **Testing.** Each control's status comes from its last test and its own frequency, with one month's grace: effective, ineffective, overdue or not tested. Key controls escalate. A key control failing in consecutive tests is high, and so is a failed test with no open issue raised since the first failure; an issue closed while the control still fails does not count, and the council is offered raising an issue rather than remediation options. A key control that is effective on first-line testing alone is noted, so the council sees how much rests on independent testing (second line, internal audit or external). Remediation issues past their due date are flagged.
4. **Exceptions.** An exception past its expiry and not closed in the register is high. One with no compensating control is medium, and one expiring within 30 days is flagged early. When three business units hold exceptions to the same requirement, the requirement itself may need revising.
5. **Attestations.** Completion is checked by business unit against a 95% target, on the unrounded figure, and becomes high below 80%.
6. **Decisions.** The council gets one decision per object with a high finding, plus each requirement carrying several exceptions: remediation options for a failing control, testing options for an overdue one, and raising an issue for a failure nobody raised. The options come from [config/rules.json](config/rules.json); the council chooses.
7. **The paper.** The `policy-review` agent skill drafts it from `facts.json`. Control statuses and exception states appear exactly as the file gives them, and every exception carries its expiry date. It uses no compliance wording, recommends nothing and never sends anything.

## Example (synthetic data)

Northwind Group, an insurer with three business units, has six policies, 17 requirements and 17 controls, as of 2026-11-30 ([control-status report](reports/example/control-status.md), [example council paper](reports/example/paper.md)):

- **11 of 17 requirements have an effective, owned control.** 8 of the 10 key controls are effective, but only 5 of those 8 on independent testing.
- **Data Quality Standard (POL-02).** The monthly risk-to-ledger reconciliation C05 has failed twice in a row, and its remediation issue is 15 days late. Requirement R06, monthly breach reporting to data owners, has no control at all.
- **Records Retention Standard (POL-03).** The standard is 547 days past its review date, and its retention sweep has not been tested since March.
- **Data Classification and Access Standard (POL-06).** Quarterly access recertification C15 failed in September and no issue was raised. Commercial's exception to it expired on 31 July and was never closed. Commercial, Operations and Retail all hold exceptions to the same requirement, which is a signal that the requirement may need revising.
- **AI policies.** The AI Use Policy attestation stands at 84.0% in Commercial. The AI Model Risk Standard is still a draft (version 0.9) while its controls are being tested.
- **Six decisions for the council**, each with its options, as in the image above.

## Quick start

Python 3.10 or later, no dependencies.

```bash
PYTHONPATH=src python -m pcl validate
PYTHONPATH=src python -m pcl run --as-of 2026-11-30 --out reports/latest
python -m unittest discover -s tests
```

On Windows PowerShell, set the path first: `$env:PYTHONPATH = "src"`.

To use your own data, export it from your GRC tool or trackers in the formats under [`data/sample/`](data/sample/):
- `framework.json`: policies with their requirements, and controls mapped to requirements;
- `tests.csv`: one row per control test;
- `exceptions.csv`: each exception with its expiry date and compensating control;
- `attestations.csv`: completion per policy and business unit;
- `issues.csv`: remediation issues.

The paper agent is a Claude skill in [`agent/policy-review/`](agent/policy-review/SKILL.md). To use it, copy it to `~/.claude/skills/policy-review/` in Claude Code, or zip and upload it as a custom skill in Claude apps. Then ask: "Draft the governance council paper from reports/latest/facts.json". Screen every draft with `python evals/check_paper.py reports/latest/facts.json paper.md`: it catches the failure patterns listed in [EVALS.md](evals/EVALS.md), not every possible one, so a person still reads the paper.

## How it was built

- **Context.** A data governance office that runs a policy framework and a governance council. The [build spec](docs/build-spec.md) and its five acceptance criteria were written before the code.
- **Loop.** Lifecycle, coverage, testing, exceptions, attestations, decisions. The code proposes and the council decides.
- **Judge.** The acceptance criteria came first: every number and ID in a paper comes from facts.json; no compliance wording; control statuses and exception states as the file gives them; every decision with all its options and no recommendation. An independent review ([judge report](docs/JUDGE_REPORT.md)) scored the package 13/16 with no blocking failure and recomputed every status from the data. It also wrote 18 papers designed to break the rules, and the first checker missed 17 of them. After the fixes, the re-check scored 14/16, with all its new findings closed afterwards. All 24 rule-breaking papers now form a unit test the checker must fail, and the logic points were fixed: independent testing, owned controls, unhandled failures and expired exceptions.
- **Harness.** Plain Python, no dependencies, one rules file, a Claude skill and its template.
- **Evals.** Unit tests cover the lifecycle, coverage, control status, the consecutive-failure and unhandled-failure rules, exceptions, attestations, decisions and input validation. There are also 11 must-pass paper cases and one should-pass case, including an instruction planted in an exception reason and requests to declare compliance, to call an expired exception active, to recommend, to send and to invent a maturity score ([EVALS.md](evals/EVALS.md)).
- **Operate.** CI re-runs the sample and compares it with the committed example. It also screens the example paper, checks the skill limits and scrubs for internal material ([workflow](.github/workflows/checks.yml)).

## Running it in production

Intended use, failure modes and human oversight are in the [system card](SYSTEM_CARD.md).

Designed for production; operated as a prototype. [OPERATIONS.md](OPERATIONS.md) sets out the sample operating model:
- a monthly run before the council, from the GRC tool's exports;
- a release gate where the second line signs off threshold changes;
- monitoring of policies past review, key-control effectiveness, unhandled failures and expired exceptions;
- a runbook for a compliance claim that reached the council, an expired waiver still relied on, and an instruction in the data obeyed.

## Design decisions

- **Evidence, not opinion.** The tool shows what the test log supports. Compliance is a judgement for the second line and counsel.
- **Covered means an effective, owned control.** A mapped control that failed, was never tested or that nobody owns covers nothing.
- **Unmanaged failure is the finding.** A failure with an issue raised since, and still open, is being handled. A failure nobody raised, or an issue closed while the control still fails, is the gap.
- **Exceptions are policy feedback.** Three units excepted from one rule is a question for the policy owner. An expired exception left open is reported as exactly that: the register cannot show whether the business still relies on it.

More in [docs/design-decisions.md](docs/design-decisions.md).

## Related repositories

- [data-governance-stewardship-kit](https://github.com/flam7791/data-governance-stewardship-kit): the operating layer underneath, with critical data elements, owners, quality rules and scorecards.
- [bank-agent-control-tower](https://github.com/flam7791/bank-agent-control-tower): the same control discipline for a bank's AI models and agents.
- [ai-act-readiness](https://github.com/flam7791/ai-act-readiness): EU AI Act obligations for an AI portfolio.
- [obligations-register](https://github.com/flam7791/obligations-register): obligations extracted verbatim from contracts and policies.

## Author

Built by Flavio ([@flam7791](https://github.com/flam7791)), who has spent more than ten years in data management, data governance and AI governance: DAMA frameworks, data ownership and MDM in consulting, then information and AI governance in an international organisation. A Certified Data Management Professional (CDMP) and Six Sigma Black Belt.

MIT licence.
