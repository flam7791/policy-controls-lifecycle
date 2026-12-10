# AGENTS.md

Instructions for coding agents working in this repository.

## Commands

```bash
python -m unittest discover -s tests
PYTHONPATH=src python -m pcl validate
PYTHONPATH=src python -m pcl run --as-of 2026-11-30 --out reports/example --sample
python evals/make_cases.py                       # rebuild eval inputs after a facts.json change
python evals/check_paper.py <facts.json> <paper.md>
python tools/check_limits.py --platform claude-skill agent/policy-review
python tools/scrub_check.py .
```

## Invariants nobody may weaken

1. No output, from the pipeline or the agent, says a policy, unit or organisation is compliant, complies or is assured.
2. A requirement is covered only by a control whose status is effective.
3. A control's status comes from its last test on or before the as-of date and its own frequency; tests after the as-of date are ignored.
4. An exception past its expiry date and still open in the register is reported as "expired, not closed", never as in use or renewed.
5. Input validation messages never quote free text from the framework or the CSV files.
6. The policy-review agent drafts; it never recommends an option, claims a decision or sends anything. Every number, date and ID in a paper comes from facts.json.
7. No runtime dependencies and no model calls in the pipeline.
8. A change to the rules or the facts.json format updates `reports/example`, the eval inputs and the CHANGELOG in the same commit, and re-runs the regression set in `evals/EVALS.md`.
