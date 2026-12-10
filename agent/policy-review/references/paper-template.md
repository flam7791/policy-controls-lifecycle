# Paper template

Fill the angle-bracket parts from facts.json.

```
DRAFT - for the governance office

**To:** Data and AI Governance Council
**From:** Data governance office
**Subject:** Policies, controls and exceptions: status and decisions, as of <as_of>

**Status.** <policies> policies: <red> red, <amber> amber, <green> green; <policies_review_overdue> past their review date. <requirements_with_effective_control> of <requirements> requirements have an effective control; without any control: <requirements_without_control>. Controls: <effective> effective, <ineffective> ineffective, <overdue> overdue for testing, <not tested> not tested; key controls effective: <key_controls_effective> of <key_controls> (independently tested: <key_controls_effective_independently_tested>). Exceptions: <exceptions_active> active, <exceptions_expired_not_closed> expired and not closed. Issues: <issues_open> open, <issues_overdue> overdue. Findings: <high> high, <medium> medium.

**Decisions for the council.**
<one block per item in decisions_for_council: the item ID and its policy, why in plain words (the finding and its detail), then "Options:" and the options as listed>

**Other red policies.** <red policies whose high findings are not all covered above, with those findings; or "None.">

**Amber.** <one line per amber policy: ID, title, its findings in a few words; omit if none>

**Green.** <count> policies with no high or medium finding. <if any low finding: "Low findings: <count>.">

**Exceptions.** <each exception that is expired, expiring soon or without a compensating control: ID, requirement, business unit, expiry date, state>

**Attestations.** <each attestation below target: policy, business unit, percentage, against the target; omit if none>
```

After the paper:

```
---

**Note for the governance office (not part of the paper):** <anything odd, or "none">

Review it and circulate it yourself if it is right; I have not sent anything.
```
