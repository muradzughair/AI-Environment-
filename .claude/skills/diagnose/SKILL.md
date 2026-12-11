---
name: diagnose
description: Diagnose why the current agent of a competition loses or scores low, using the latest baseline results. Use when the user asks why the agent is weak.
argument-hint: <competition>
---
Diagnose competition $0.

1. Find the newest results/$0/*_baseline run. If none, run the evaluator first:
   python harness/evaluate.py $0 --agent competitions/$0/agent --label baseline
2. Delegate to the failure-analyst with that run folder.
3. Summarize the top three failure groups with counts and evidence.
4. For the top group, state one testable hypothesis the user can pass to /experiment.
Do not change any code.
