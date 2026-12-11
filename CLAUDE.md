# AI Competition Lab

## Objective
Build competitive agents through measured experiments. Evidence beats opinion.

## Layout
- competitions/<name>/: README.md (rules), config.json, scorer.py or referee/, test-cases/,
  agent/ (current best, promoted only), candidates/<exp-id>/ (one folder per experiment)
- harness/: evaluation engine (run.py, evaluate.py, compare.py, metrics.py, integrity.py)
- results/<competition>/<run_id>/: summary.json, results.jsonl (never edit)
- experiments/experiments.csv: written only by compare.py --record
- experiments/reports/<exp-id>.md: one report per experiment

## Protected (blocked by settings and a hook; do not try to work around)
harness/**, competitions/*/scorer.py, competitions/*/config.json,
competitions/*/test-cases/**, competitions/*/referee/**, experiments/experiments.csv,
.claude/settings.json, .claude/hooks/**
If a protected file looks wrong, stop and tell the user. Never edit it yourself.

## Commands
- Evaluate:  python harness/evaluate.py <comp> --agent <dir> --label <label> [--opponent <dir>]
- Compare:   python harness/compare.py <baseline_run> <candidate_run> --hypothesis "..." --record
- Versus:    python harness/compare.py <candidate_run> --hypothesis "..." --record
- Integrity: python harness/integrity.py   (check only; locking is done by the user)

## Rules
1. Never claim an improvement without a compare.py ACCEPT.
2. Never modify the evaluator, scorer, referee or test cases.
3. Never edit agent/ except to promote an ACCEPTed and reviewed candidate.
4. One hypothesis per experiment, one candidate folder per experiment.
5. Same baseline, same test cases, same seeds for every comparison.
6. Record failed experiments too (compare.py --record does this).
7. Correctness first: a candidate with new invalid, timeout or crash cases is rejected.
8. Stay inside the competition time limit with a safety margin of at least 20%.
9. Delegate research, failure analysis, implementation and review to subagents.
10. In reports, separate verified facts (numbers from results/) from hypotheses.

## Experiment report (experiments/reports/<exp-id>.md)
Hypothesis, change made, test cases or seeds, baseline result, candidate result,
runtime, regressions, decision, next idea.
