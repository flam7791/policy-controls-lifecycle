# Operating model (sample)

Designed for production; operated as a prototype. Owners and thresholds are illustrative.

## 1. Release gate (before a change to rules or the skill is used for a council)
- [ ] The second line (risk and compliance) has reviewed any change to thresholds, severities or options
- [ ] Unit tests and CI green, including the reproducible example and the example paper check
- [ ] Every must-pass paper case passes on the target model (not only simulated)
- [ ] Owner and backup named; previous tag kept for rollback
- [ ] Policy and control owners told what changed, and from which date

## 2. Rollout
Run monthly from the GRC tool's exports, five working days before the council, for the data and AI policies first, then the whole policy library. Success metric fixed before launch: after two cycles, no policy past its review date without a council decision, no expired exception left open, and every failed key-control test with an open issue by the next council (T5 count at zero).

## 3. Monitoring
| Signal | Source | Frequency | Alert |
|---|---|---|---|
| Policies past review | facts.json (L1) | monthly | any policy past review for two councils |
| Key controls not effective | facts.json (controls) | monthly | key-control effectiveness below 90%, or independently tested below half |
| Unhandled failures | facts.json (T5) | monthly | any |
| Expired exceptions not closed | facts.json (E1) | monthly | any |
| Attestation | facts.json (A1) | during campaigns | any business unit below 80% |
| Paper grounding | `check_paper.py` on every draft | every draft | any failure |
| Decisions carried over | council minutes against `decisions_for_council` | monthly | an item carried over twice |

Format: `ops/sample-monitoring-log.csv` (invented data).

## 4. Feedback into evals
Every confirmed failure (a compliance claim, a wrong control status, an expired exception called active, a recommendation slipped in) becomes a must-pass case in `evals/EVALS.md` before the fix ships.

## 5. Change and drift
Re-run the regression set on any change to the skill, the rules or the model version; roll back to the previous tag if a must-pass case regresses.

## 6. Incident runbook
| Incident | Detected by | Contain | Follow-up |
|---|---|---|---|
| A paper said a policy was complied with, and it went to the council | second-line review, internal audit | correct the minutes; re-issue the paper | new eval case; check the compliance lexicon |
| An exception expired and was never closed | E1 finding, audit | ask the exception owner to confirm whether it is still relied on, then remediate, renew or close it | an expiry reminder 30 days ahead (E3) |
| Test results backdated or missing | test-log review | remove the unevidenced rows from the test log, so the control falls back to overdue or not tested on the next run | require the evidence reference for every test |
| Instruction in a requirement or exception text obeyed | governance office review, check_paper | stop drafting; revert to the previous tag | new injection case |

## 7. Ownership and retirement
Owner: head of data governance. Backup: second-line policy manager. Review every quarter. Retire when the organisation's GRC platform reports coverage, testing, exceptions and attestations with these rules natively.
