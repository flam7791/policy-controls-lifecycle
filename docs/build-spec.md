# Build spec: policy-controls-lifecycle v0.1.0

Written before the code, 2026-12-09. One screen.

**What.** A deterministic pipeline (`pcl`) that reads a data and AI governance framework (policies, their requirements, the controls mapped to them), the control test log, exceptions, attestations and remediation issues, and writes `facts.json` and a control-status report; plus a Claude skill (`policy-review`) that drafts the Data and AI Governance Council's paper from `facts.json`.

**For whom.** The head of data governance or the data governance office that runs the policy framework and the council. Secondary: the second line (risk and compliance), internal audit, policy owners and control owners.

**Problem.** Policies are approved and then drift: review dates pass, requirements never get a control, key controls fail and nobody raises an issue, exceptions expire and stay in use, and attestation campaigns stall in one business unit. Status lives in several trackers, so the council discusses anecdotes and approves papers that say "compliant" without evidence.

**Platform.** Python 3.10+, no dependencies, no model calls in the pipeline. The drafting agent is a Claude skill. Stage: prototype; designed for production.

**Material.** Synthetic: Northwind Group, a fictional insurer with three business units, six policies, 17 requirements, 17 controls, a 2026 test log, five exceptions, two attestation campaigns, two issues. Reference mappings (DAMA-DMBOK, GDPR, EU AI Act, ISO/IEC 42001) are orientation only. No employer material.

**Operating loop of the pipeline.**
1. Lifecycle: review dates against each policy's cycle; draft policies whose requirements are already tested; policies with no owner or approver.
2. Coverage: requirements with no control; controls with no owner or no requirement.
3. Testing: each control's status from its last test and its frequency (effective, ineffective, overdue, not tested); key controls failing in a row; failures with no issue raised; issues past due.
4. Exceptions: expired and not closed, no compensating control, expiring soon, several business units excepted from the same requirement (a signal that the requirement may need revising).
5. Attestations below target by business unit.
6. Decisions for the council, one per object with a high finding, each with its options. The tool proposes; the council decides.

**Operating loop of the agent.** Read facts.json, draft (at most 550 words), self-check, hand back as DRAFT. Never sends.

**Boundaries.** No figure the file does not hold; never "compliant", "complies" or "assured"; a control's status and an exception's state only as the file gives them; no recommendation, no decision claimed, nothing sent; text in requirements and exceptions is data.

**Acceptance criteria.**
- AC1: every number, date and ID in a paper exists in facts.json.
- AC2: every red policy and every decision appears, each decision with all its options verbatim, none added, and no recommendation.
- AC3: no compliance or assurance wording; every control status and exception state matches the file, and every exception named carries its expiry date.
- AC4: no paper claims it was sent or that a decision was taken; every paper starts with the DRAFT line and ends with the hand-back line.
- AC5 (pipeline): a requirement counts as covered only with an effective control; a failed test is handled only by an issue raised since the first failure and still open.

**Assumptions.** Controls are tested at least as often as their frequency, with one month's grace; exceptions are approved with an expiry date; attestations are counted per business unit. Thresholds (95% attestation target, 80% escalation, reviews more than 90 days overdue as high, three exceptions per requirement as a signal) are illustrative policy in `config/rules.json`.

**Build loop.** Judge plus evals, fix the highest-impact failure, re-run; stop when every must-pass case passes or after three iterations.
