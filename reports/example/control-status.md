# Policy and control status, as of 2026-11-30

SAMPLE DATA: Northwind Group (fictional insurer with three business units).

PROPOSALS for the Data and AI Governance Council; control status rests on the test log, not a compliance opinion. Rules version 2026-12-10.

**Policies:** 6 (3 red, 2 amber, 1 green; 1 past their review date). **Requirements:** 17, of which 11 have an effective control; without any control: 1. **Controls:** 17 (12 effective, 2 ineffective, 2 overdue for testing, 1 not tested; key controls effective: 8 of 10, of which independently tested: 5). **Exceptions:** 4 active, 1 expired and not closed. **Issues:** 1 open, 1 overdue. Findings: 6 high, 10 medium, 5 low.

## Decisions for the council

- **R06** (POL-02; K1: requirement has no control: not operationalised): assign a control owner and design a control by a date; accept the gap as a recorded risk with an expiry.
- **C05** (POL-02; T4: key control failed in consecutive tests: 2 failed tests in a row, last on 2026-10-31): approve a remediation plan with dates; add a compensating control until the control passes; escalate to the risk committee.
- **POL-03** (POL-03; L1: policy review overdue: due 2025-06-01, 547 days overdue): re-approve the current version with a dated review; revise the policy before re-approval; retire the policy.
- **C15** (POL-06; T5: failed test with no issue raised: test of 2026-09-29): raise an issue with an owner and a due date; accept the failure as a recorded risk until the next test.
- **EX-01** (POL-06; E1: exception expired but not closed in the register: R16, Commercial, expired 2026-07-31): renew the exception with a new expiry and a compensating control; require remediation by a date; escalate to the risk committee.
- **R16** (POL-06; E4: several business units hold exceptions to the same requirement: 3 exceptions (Commercial, Operations, Retail)): revise the requirement; keep the requirement and fund remediation in the business units concerned.

## Policies

| Policy | Version | Status | Owner | Next review | Requirements with an effective control | RAG |
|---|---|---|---|---|---|---|
| POL-01 Data Governance Policy | 3.0 | approved | Chief Data Officer | 2027-01-15 | 3 of 3 | green |
| POL-02 Data Quality Standard | 2.1 | approved | Head of Data Governance | 2027-03-01 | 1 of 3 | red |
| POL-03 Records Retention Standard | 1.4 | approved | Head of Records Management | 2025-06-01 (547 days overdue) | 1 of 2 | red |
| POL-04 AI Use Policy | 1.0 | approved | Chief Data Officer | 2027-02-01 | 3 of 4 | amber |
| POL-05 AI Model Risk Standard | 0.9 | draft | Head of Model Risk | not approved | 1 of 2 | amber |
| POL-06 Data Classification and Access Standard | 2.0 | approved | Chief Information Security Officer | 2027-05-01 | 2 of 3 | red |

## Requirements and controls

| Requirement | Policy | Controls | Coverage | Exceptions | References |
|---|---|---|---|---|---|
| R01 Every critical data element has a named data owner and data steward. | POL-01 | C01 | effective control | - | DAMA-DMBOK: Data Governance |
| R02 Data-quality issues on critical data are acknowledged by the owner's team within 5 working days. | POL-01 | C02 | effective control | - | DAMA-DMBOK: Data Quality |
| R03 New data sources are registered in the data catalogue before they feed management or regulatory reporting. | POL-01 | C03 | effective control | - | DAMA-DMBOK: Metadata |
| R04 Every critical data element has data-quality rules with thresholds. | POL-02 | C04 | effective control | - | DAMA-DMBOK: Data Quality |
| R05 Risk reports reconcile to the general ledger every month. | POL-02 | C05 | no effective control | - | DAMA-DMBOK: Data Quality |
| R06 Data-quality breaches above threshold are reported to the data owner every month. | POL-02 | - | no control | - | DAMA-DMBOK: Data Quality |
| R07 Records are kept for the period in the retention schedule, then deleted or reviewed. | POL-03 | C06 | no effective control | EX-05 | GDPR Art. 5(1)(e); DAMA-DMBOK: Document and Content Management |
| R08 A legal hold suspends the deletion of the records it covers. | POL-03 | C07 | effective control | - | DAMA-DMBOK: Document and Content Management |
| R09 Every AI system in use is registered in the AI inventory with an accountable owner. | POL-04 | C08 | effective control | - | ISO/IEC 42001 |
| R10 Staff who use AI tools complete AI literacy training. | POL-04 | C09 | no effective control | - | EU AI Act Art. 4 |
| R11 Personal data is not entered into public generative AI tools. | POL-04 | C10 | effective control | EX-04 | GDPR Art. 5(1)(f) |
| R12 A high-impact AI use has an impact assessment before go-live. | POL-04 | C11 | effective control | - | ISO/IEC 42001 |
| R13 AI models are independently validated before use and at least once a year. | POL-05 | C12 | effective control | - | Model risk management practice |
| R14 Model performance is monitored against thresholds set at validation. | POL-05 | C13 | no effective control | - | ISO/IEC 42001 |
| R15 Data is classified when it is created. | POL-06 | C14 | effective control | - | DAMA-DMBOK: Data Security |
| R16 Access to restricted data is recertified every quarter. | POL-06 | C15 | no effective control | EX-01, EX-02, EX-03 | GDPR Art. 32; DAMA-DMBOK: Data Security |
| R17 Restricted data is not sent outside the group without approval. | POL-06 | C16 | effective control | - | GDPR Art. 32 |

## Controls

| Control | Owner | Key | Every (months) | Last test | Result | Status |
|---|---|---|---|---|---|---|
| C01 Quarterly ownership review of the critical data element register | Data Governance Office | yes | 3 | 2026-09-22 | pass | effective |
| C02 Monitoring of the issue acknowledgement SLA | Data Governance Office | yes | 1 | 2026-11-28 | pass | effective |
| C03 Catalogue registration gate in the data platform | Head of Data Platform | no | 3 | 2026-09-15 | pass | effective |
| C04 Coverage check of data-quality rules on critical data elements | Head of Data Governance | yes | 1 | 2026-11-28 | pass | effective |
| C05 Monthly reconciliation of risk reports to the general ledger | Head of Finance Reporting | yes | 1 | 2026-10-31 | fail | ineffective |
| C06 Quarterly sweep of records past their retention period | Head of Records Management | no | 3 | 2026-03-25 | pass | overdue |
| C07 Legal-hold flag blocks deletion | Head of Records Management | no | 12 | 2026-02-10 | pass | effective |
| C08 Reconciliation of the AI inventory with procurement and expense data | AI Governance Lead | yes | 3 | 2026-10-14 | pass | effective |
| C09 Tracking of AI literacy training completion | Head of Learning | no | 1 | 2026-08-31 | pass | overdue |
| C10 Web gateway blocks unapproved generative AI sites | Chief Information Security Officer | yes | 3 | 2026-09-10 | pass | effective |
| C11 AI impact assessment gate at the change board | AI Governance Lead | yes | 3 | 2026-09-25 | pass | effective |
| C12 Independent validation schedule for AI models | Head of Model Risk | yes | 3 | 2026-10-20 | pass | effective |
| C13 Model performance monitoring against thresholds | - | no | 1 | 2026-10-31 | pass | effective |
| C14 Default classification label on new documents | Chief Information Security Officer | no | 3 | 2026-09-18 | pass | effective |
| C15 Quarterly recertification of access to restricted data | Head of Identity and Access Management | yes | 3 | 2026-09-29 | fail | ineffective |
| C16 Data-loss prevention rule on outbound email | Chief Information Security Officer | yes | 1 | 2026-11-27 | pass | effective |
| C17 Annual review of data-sharing agreements | Head of Procurement | no | 12 | - | - | not tested |

## Exceptions

| Exception | Requirement | Business unit | Compensating control | Expires | State |
|---|---|---|---|---|---|
| EX-01 | R16 | Commercial | Manual review by IT security twice a year | 2026-07-31 | expired, not closed |
| EX-02 | R16 | Operations | none | 2027-03-31 | active |
| EX-03 | R16 | Retail | Contractual access attestation from the supplier each quarter | 2026-12-20 | active |
| EX-04 | R11 | Commercial | Only anonymised text may be translated | 2027-01-31 | active |
| EX-05 | R07 | Operations | Deletion queue held and logged | 2027-06-30 | active |

## Attestations

| Policy | Business unit | Period | Attested | In scope | % |
|---|---|---|---|---|---|
| POL-04 | Retail | 2026 | 1182 | 1240 | 95.3 |
| POL-04 | Commercial | 2026 | 437 | 520 | 84.0 |
| POL-04 | Operations | 2026 | 664 | 700 | 94.9 |
| POL-06 | Retail | 2026 | 1217 | 1240 | 98.1 |
| POL-06 | Commercial | 2026 | 503 | 520 | 96.7 |
| POL-06 | Operations | 2026 | 686 | 700 | 98.0 |

## Findings by policy

**POL-01 Data Governance Policy** (green): T6 low C02: key control effective on first-line testing only, no independent test: last tested by the first line on 2026-11-28.

**POL-02 Data Quality Standard** (red): K1 high R06: requirement has no control: not operationalised; T4 high C05: key control failed in consecutive tests: 2 failed tests in a row, last on 2026-10-31; I1 medium ISS-01: remediation issue past its due date: control C05, due 2026-11-15, 15 days overdue; T6 low C04: key control effective on first-line testing only, no independent test: last tested by the first line on 2026-11-28.

**POL-03 Records Retention Standard** (red): L1 high POL-03: policy review overdue: due 2025-06-01, 547 days overdue; T1 medium C06: control test overdue for its frequency: last tested 2026-03-25, every 3 months.

**POL-04 AI Use Policy** (amber): T1 medium C09: control test overdue for its frequency: last tested 2026-08-31, every month; A1 medium POL-04: attestation below target: Commercial 84.0%, target 95%; A1 medium POL-04: attestation below target: Operations 94.9%, target 95%.

**POL-05 AI Model Risk Standard** (amber): L2 medium POL-05: policy still in draft while its requirements are tested as if in force: version 0.9; K2 medium C13: control has no owner.

**POL-06 Data Classification and Access Standard** (red): T3 high C15: last control test failed: failed on 2026-09-29; key control; T5 high C15: failed test with no issue raised: test of 2026-09-29; E1 high EX-01: exception expired but not closed in the register: R16, Commercial, expired 2026-07-31; E2 medium EX-02: exception has no compensating control: R16, Operations; E4 medium R16: several business units hold exceptions to the same requirement: 3 exceptions (Commercial, Operations, Retail); T6 low C16: key control effective on first-line testing only, no independent test: last tested by the first line on 2026-11-27; E3 low EX-03: exception expires soon: R16, Retail, expires 2026-12-20.

**Framework:** K3 low C17: control is not mapped to any requirement; T2 medium C17: control never tested.
