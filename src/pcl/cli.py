"""pcl command line: validate, run."""
from __future__ import annotations

import argparse
import sys
from datetime import date

from . import engine, io, report


def _load(args):
    try:
        fw = io.load_json(args.framework)
    except (OSError, ValueError):
        return None, ["framework file missing or not valid JSON"]
    return fw, io.validate_framework(fw)


def cmd_validate(args) -> int:
    _, problems = _load(args)
    for p in problems:
        print(f"error: {p}")
    print("framework ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def cmd_run(args) -> int:
    fw, problems = _load(args)
    if not problems:
        try:
            ins = (io.load_tests(args.tests), io.load_exceptions(args.exceptions), io.load_attestations(args.attestations),
                   io.load_issues(args.issues))
        except (OSError, io.InputError) as exc:
            problems = [str(exc)]
    if problems:
        for x in problems:
            print(f"error: {x}")
        print("Fix the inputs first: nothing was assessed.")
        return 1
    result = engine.assess(fw, *ins, io.load_rules(args.rules), date.fromisoformat(args.as_of))
    f = report.facts(result, sample=args.sample)
    report.write_all(f, args.out)
    s = f["summary"]
    print(f"{s['policies']} policies: {s['by_rag']['red']} red, {s['by_rag']['amber']} amber, {s['by_rag']['green']} green. "
          f"{s['requirements_with_effective_control']} of {s['requirements']} requirements have an effective control. "
          f"{s['decisions']} decision(s) for the council. Reports in {args.out}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pcl", description=__doc__)
    ap.add_argument("--rules", default=str(io.CONFIG))
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("validate", cmd_validate), ("run", cmd_run)):
        p = sp.add_parser(name)
        p.add_argument("--framework", default="data/sample/framework.json")
        p.set_defaults(fn=fn)
        if name == "run":
            for k in ("tests", "exceptions", "attestations", "issues"):
                p.add_argument(f"--{k}", default=f"data/sample/{k}.csv")
            p.add_argument("--as-of", default=date.today().isoformat())
            p.add_argument("--out", default="reports/latest")
            p.add_argument("--sample", action="store_true")
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
