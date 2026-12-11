---
name: experiment
description: Run one complete experiment on a competition, from hypothesis to recorded decision.
argument-hint: <competition> <hypothesis or "auto">
disable-model-invocation: true
---
Run one experiment on competition $0. Hypothesis: $ARGUMENTS

1. Read competitions/$0/README.md, config.json, and the last 20 rows of
   experiments/experiments.csv for this competition. Do not repeat a rejected idea
   unless you say what is different.
2. Find the current baseline run: the newest results/$0/*_baseline folder.
   If none exists, stop and tell the user to run /new-competition or a baseline first.
3. If the hypothesis is "auto", use the failure-analyst on the baseline run, then the
   researcher, and pick the single most promising, cheapest hypothesis.
4. Pick the next id: exp-NNN-<short-slug>. Write the hypothesis and the success metric
   into experiments/reports/<exp-id>.md before any code changes.
5. Delegate to the implementer: candidate folder competitions/$0/candidates/<exp-id>/.
6. Evaluate: python harness/evaluate.py $0 --agent competitions/$0/candidates/<exp-id> --label <exp-id>
   For versus competitions add --opponent competitions/$0/agent.
7. Compare with --record and the hypothesis text. If README.md has a line
   "Noise floor: --min-rel-delta X", pass that flag too.
8. If ACCEPT and a competitions/$0-holdout folder exists, evaluate the candidate and
   agent/ there too and compare; a REJECT on holdout blocks promotion.
   Then delegate to the reviewer. If APPROVE, promote:
   copy the candidate over agent/, run a new evaluation labelled baseline,
   then git add -A and git commit -m "<exp-id>: promote" and git tag <comp>-best-<exp-id>.
9. If REJECT or BLOCK, keep the candidate folder, do not touch agent/.
10. Finish the report (numbers copied from summary.json, not retyped from memory)
    and commit it. Reply with the decision and the one next idea.
