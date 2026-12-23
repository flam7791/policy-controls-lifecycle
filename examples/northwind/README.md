# Northwind, chapter 6 of 6: do our own rules work?

Northwind Group (fictional bank and insurer) runs eight AI use cases. Six tools look at the same eight, each using
what the others produced, as of 2026-11-30. Synthetic data.

- **Takes:** the November control tests, read off the results of chapters 1, 3, 4 and 5.
- **Finds:** 5 of 8 controls failed in November on what the other tools found.
- **Gives:** decisions for the governance council.

Try it in the browser: [Do our own rules work?](https://flam7791.github.io/policy-controls-lifecycle/)

| Chapter | Question | Repository |
|---|---|---|
| 1 | What do the models cost, and what leaves the building? | [governed-llm-gateway](https://github.com/flam7791/governed-llm-gateway) |
| 2 | Do people use it? | [ai-adoption-tracker](https://github.com/flam7791/ai-adoption-tracker) |
| 3 | Is it worth it? | [ai-value-realisation](https://github.com/flam7791/ai-value-realisation) |
| 4 | Is it allowed? | [ai-act-readiness](https://github.com/flam7791/ai-act-readiness) |
| 5 | Is it under control? | [bank-agent-control-tower](https://github.com/flam7791/bank-agent-control-tower) |
| 6 | Do our own rules work? | this one |

The board reads all six on [one page](https://flam7791.github.io/governed-ai-platform/). These files are
written by [run_case.py](https://github.com/flam7791/governed-ai-platform/blob/main/northwind/run_case.py), and
its CI fails if two tools contradict each other. Do not edit them by hand.
