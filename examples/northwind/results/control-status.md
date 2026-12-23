# Policy and control status, as of 2026-11-30

SAMPLE DATA: Northwind Group (fictional bank and insurer).

PROPOSALS for the Data and AI Governance Council; control status rests on the test log, not a compliance opinion. Rules version 2026-12-10.

**Policies:** 3 (2 red, 0 amber, 1 green; 0 past their review date). **Requirements:** 8, of which 3 have an effective control; without any control: 0. **Controls:** 8 (3 effective, 5 ineffective, 0 overdue for testing, 0 not tested; key controls effective: 1 of 5, of which independently tested: 1). **Exceptions:** 1 active, 0 expired and not closed. **Issues:** 1 open, 1 overdue. Findings: 9 high, 5 medium, 1 low.

## Decisions for the council

- **C01** (POL-01; T4: key control failed in consecutive tests: 2 failed tests in a row, last on 2026-11-30): approve a remediation plan with dates; add a compensating control until the control passes; escalate to the risk committee.
- **C02** (POL-01; T5: failed test with no issue raised: test of 2026-11-30): raise an issue with an owner and a due date; accept the failure as a recorded risk until the next test.
- **C03** (POL-01; T5: failed test with no issue raised: test of 2026-11-30): raise an issue with an owner and a due date; accept the failure as a recorded risk until the next test.
- **POL-01** (POL-01; A1: attestation below target: Recruiters and hiring managers 36.7%, target 95%): set a completion deadline and report again next month; escalate to the business unit's executive.
- **C05** (POL-02; T4: key control failed in consecutive tests: 2 failed tests in a row, last on 2026-11-30): approve a remediation plan with dates; add a compensating control until the control passes; escalate to the risk committee.
- **C04** (POL-02; T5: failed test with no issue raised: test of 2026-11-30): raise an issue with an owner and a due date; accept the failure as a recorded risk until the next test.

## Policies

| Policy | Version | Status | Owner | Next review | Requirements with an effective control | RAG |
|---|---|---|---|---|---|---|
| POL-01 AI Use Policy | 2.0 | approved | Chief Data and AI Officer | 2027-03-02 | 0 of 3 | red |
| POL-02 AI Model and Agent Risk Standard | 1.1 | approved | Head of Model Risk | 2027-04-13 | 1 of 3 | red |
| POL-03 AI Value Standard | 1.0 | approved | Chief Financial Officer | 2027-05-04 | 2 of 2 | green |

## Requirements and controls

| Requirement | Policy | Controls | Coverage | Exceptions | References |
|---|---|---|---|---|---|
| R01 Every AI system has a named accountable owner. | POL-01 | C01 | no effective control | - | ISO/IEC 42001 |
| R02 No AI use is a practice prohibited by the EU AI Act. | POL-01 | C02 | no effective control | - | EU AI Act Art. 5 |
| R03 Staff who use AI complete AI literacy training. | POL-01 | C03 | no effective control | - | EU AI Act Art. 4 |
| R04 A material model is independently validated before use and once a year. | POL-02 | C04 | no effective control | - | PRA SS1/23 |
| R05 An agent never uses a high-impact tool without approval in a material process. | POL-02 | C05 | no effective control | - | PRA SS1/23 |
| R06 Every model call goes through the group gateway. | POL-02 | C06 | effective control | EX-01 | DORA Art. 28 |
| R07 A scaled use case has value signed off by Finance. | POL-03 | C07 | effective control | - | Group finance manual |
| R08 A pilot is scaled, changed or stopped within six months. | POL-03 | C08 | effective control | - | Group finance manual |

## Controls

| Control | Owner | Key | Every (months) | Last test | Result | Status |
|---|---|---|---|---|---|---|
| C01 Monthly review of the AI register for systems without an owner | AI Governance Office | yes | 1 | 2026-11-30 | fail | ineffective |
| C02 AI Act screening of every use case | General Counsel | yes | 1 | 2026-11-30 | fail | ineffective |
| C03 AI literacy completion report | Head of Learning | no | 1 | 2026-11-30 | fail | ineffective |
| C04 Validation status of tier 1 models | Head of Model Risk | yes | 1 | 2026-11-30 | fail | ineffective |
| C05 Review of agent permissions and autonomy | Chief Information Security Officer | yes | 1 | 2026-11-30 | fail | ineffective |
| C06 Reconciliation of the gateway ledger with the usage log | Head of AI Platform | yes | 1 | 2026-11-30 | pass | effective |
| C07 Finance sign-off of scaled use cases | Head of Group Controlling | no | 1 | 2026-11-30 | pass | effective |
| C08 Pilots older than six months | AI Governance Office | no | 1 | 2026-11-30 | pass | effective |

## Exceptions

| Exception | Requirement | Business unit | Compensating control | Expires | State |
|---|---|---|---|---|---|
| EX-01 | R06 | Insurance | Quarterly export of its decision log | 2026-12-20 | active |

## Attestations

| Policy | Business unit | Period | Attested | In scope | % |
|---|---|---|---|---|---|
| POL-01 | Customer advisers | 2026 | 52 | 60 | 86.7 |
| POL-01 | Life underwriters | 2026 | 26 | 28 | 92.9 |
| POL-01 | Recruiters and hiring managers | 2026 | 11 | 30 | 36.7 |
| POL-01 | Payments investigators | 2026 | 21 | 24 | 87.5 |

## Findings by policy

**POL-01 AI Use Policy** (red): T4 high C01: key control failed in consecutive tests: 2 failed tests in a row, last on 2026-11-30; T5 high C01: failed test with no issue raised: test of 2026-11-30; T3 high C02: last control test failed: failed on 2026-11-30; key control; T5 high C02: failed test with no issue raised: test of 2026-11-30; T5 high C03: failed test with no issue raised: test of 2026-11-30; A1 high POL-01: attestation below target: Recruiters and hiring managers 36.7%, target 95%; T3 medium C03: last control test failed: failed on 2026-11-30; A1 medium POL-01: attestation below target: Customer advisers 86.7%, target 95%; A1 medium POL-01: attestation below target: Life underwriters 92.9%, target 95%; A1 medium POL-01: attestation below target: Payments investigators 87.5%, target 95%.

**POL-02 AI Model and Agent Risk Standard** (red): T3 high C04: last control test failed: failed on 2026-11-30; key control; T5 high C04: failed test with no issue raised: test of 2026-11-30; T4 high C05: key control failed in consecutive tests: 2 failed tests in a row, last on 2026-11-30; I1 medium ISS-01: remediation issue past its due date: control C05, due 2026-11-20, 10 days overdue; E3 low EX-01: exception expires soon: R06, Insurance, expires 2026-12-20.

**POL-03 AI Value Standard** (green): none.
