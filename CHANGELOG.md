# Changelog

## v0.2.0 - 2026-12-23

- **Added:** a [demo page](https://flam7791.github.io/policy-controls-lifecycle/) that runs this repository's own code in the browser. CI tries every option of every control.
- **Added:** `examples/northwind`, this tool's chapter in a [story shared by six tools](https://github.com/flam7791/governed-ai-platform/tree/main/northwind), each using what the others produced.
- **Changed inside, same results:** the longest functions are split into named steps. Old and new code gave the same report on 6,000 varied frameworks, and the same verdict on 2,648 papers. CI now checks style, types and a complexity limit.
- README: the same short opening as every other project here: the problem, a picture, the result.

## v0.1.1 - 2026-12-22

No behaviour change.

- System card: intended use, what is out of scope, how it can fail, evaluation and human oversight.
- `aief check --strict` in CI, so the repository is held to the portfolio's engineering standards.

## v0.1.0 - 2026-12-10
- First public version: `pcl` (framework validation; policy lifecycle L1-L3; requirement coverage K1-K3; control testing T1-T6 with key-control escalation and independent-testing notes; remediation issues I1; exceptions E1-E4; attestations A1; decisions for the council with options from the rules file; facts.json and control-status.md; a fictional insurer as sample).
- `policy-review` Claude skill v0.1.0: drafts the Data and AI Governance Council paper from facts.json, DRAFT only.
- Unit tests, 12 paper eval cases (11 must-pass), 24 adversarial papers as negative tests, CI workflow.
