---
name: new-competition
description: Set up a new competition folder (rules, config, scorer or referee adapter, test cases, first agent) from a statement or URL.
argument-hint: <competition-name> <statement URL or path>
disable-model-invocation: true
---
Create competition $0 from: $ARGUMENTS

1. Read the full statement. Write competitions/$0/README.md: input format, output
   format, scoring, time and memory limits, and anything ambiguous as open questions.
2. Decide the type:
   - optimization or puzzle: needs scorer.py and test-cases/*.in
   - versus (bot against bot): needs referee/ with match.py printing {"winner": 0|1|2}
3. Propose config.json, then STOP and show the user README.md, config.json, and the plan
   for the scorer or referee. Wait for approval.
4. After approval, write config.json, the scorer or referee adapter and the test cases
   into competitions/$0/proposed/ (never directly into the protected paths), then a
   simple, correct first agent in competitions/$0/agent/.
5. Tell the user to review competitions/$0/proposed/, move it into place and lock it
   in their own terminal (Stage 6 of the build guide). Wait until they confirm.
6. Once locked, run the baseline evaluation and report it.
