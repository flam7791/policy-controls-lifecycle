# System card: policy-controls-lifecycle

| | |
|---|---|
| Type | Policy, control, exception and attestation status from evidence |
| Model | The code is deterministic, has no dependencies, makes no model or network call and runs offline. The optional Claude skill `agent/policy-review` drafts the paper for the governance council. |
| Stage | Prototype on synthetic data; [OPERATIONS.md](OPERATIONS.md) is a sample operating model |

## Intended use

Show a governance council which policies are past review, which controls fail or were not tested,
which exceptions have expired and what it has to decide.

## Out of scope

- Any statement of compliance or assurance
- Testing a control
- Granting or renewing an exception

## Data

A fictional framework. Real use holds audit findings, which are sensitive.

## How it can fail

- **A test result is recorded wrongly.** The tool reads the evidence and does not re-perform the
  test. Controls effective on first-line testing alone are counted, so the council sees how much
  rests on it.
- **A paper softens a finding in new wording.** The first checker missed 17 of the independent
  review's 18 test papers. All 24 are caught now; it recognises known patterns only.
- **Coverage reads as sufficiency.** A requirement can be covered by a control that is effective
  and still too weak.

## Evaluation

30 unit tests and a reproducible example, in CI. Paper: 11 of 11 must-pass cases, model-run with
Claude.

## Human oversight

The governance office reads each paper. The second line signs off threshold changes. The council
chooses among the options listed.

## Running without a commercial API

The code never needs one. The skill's instructions are plain text and can be given to a local
open-weight model, but they have been evaluated with Claude only: run the twelve cases in
`evals/EVALS.md` on the model you choose, and screen its output with `evals/check_paper.py`, before
relying on it.
