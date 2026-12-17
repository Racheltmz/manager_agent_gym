---
name: fix-workflow
description: Copy one MA-Gym workflow, check it against ABC, let the user decide every issue, apply the fixes and freeze it (D16, D17).
argument-hint: <workflow folder name>
disable-model-invocation: true
---

Fix the workflow `$ARGUMENTS`. You talk to the user; the agents do the work.

**Rules**
- Generate only. Never run the benchmark: no `scripts/run.sh`, `examples/run_examples.py`, `examples/cli.py` or any model call of the benchmark.
- Never edit `examples/end_to_end_examples/`.
- Give the agents only the workflow name, mode and, when applying a fix, the issue id. Pass no hints about problems you know of, and do not read the known-issues list in `work_plan.md` yourself.
- Show the user one issue at a time, in short plain language.

**Steps**
1. Check `examples/end_to_end_examples/$ARGUMENTS/` exists. If `examples/end_to_end_benchmark/$ARGUMENTS/issues.yaml` exists, resume from it; if it is already frozen, stop and say so.
2. Copy the workflow's `.py` files into `examples/end_to_end_benchmark/$ARGUMENTS/`. Make sure `examples/end_to_end_benchmark/__init__.py` exists. (Two workflows name the file `preference.py`; keep names as they are.)
3. Run the `abc-reviewer` agent in mode `base`. Save its issues to `issues.yaml`, each with `decision: null`.
4. Also apply D5, already decided: no built-in preference updates; everyone who ever joins the team is present from t=0; nobody leaves. Also apply D18, already decided: every human worker becomes an AI agent with the same role, description and capabilities. With no source for a needed fact, ask; do not guess.
5. Take the user through the issues one at a time. Save each decision (with the date) as it is made, then run the `builder` agent in mode `apply-fixes` for that issue id before the next issue, and show what changed. A decision that needs no edit is only saved.
6. Check it loads (no model call):
   `uv run python -c "import importlib as i; n='examples.end_to_end_benchmark.$ARGUMENTS.'; print(len(i.import_module(n+'workflow').create_workflow().tasks), 'tasks')"`
   Show the user the diff against the original. Do this once every issue is decided.
7. Run `abc-reviewer` again on the edited copy, and `realworld-reviewer` in mode `base` to fact-check it against the folder's `sources.md`. Take the user through their issues. At most two revision rounds; anything left goes to the user.
8. Ask the user to verify. Only on their yes, run `shasum -a 256` on the copied `.py` files and record `frozen: {date, hashes}` in `issues.yaml`.
