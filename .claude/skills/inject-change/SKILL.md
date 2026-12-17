---
name: inject-change
description: Add one sourced change record (task, goal or preference) to a frozen workflow, with the user picking the change and deciding the reviewers' issues (D16).
argument-hint: <workflow folder name> <task|goal|preference>
disable-model-invocation: true
---

Add one change to a frozen workflow: `$ARGUMENTS`. You talk to the user; the agents do the work.

**Rules**
- Generate only. Never run the benchmark.
- Changes are records in `changes.yaml`. Never edit the workflow's `.py` files here (D16), and never edit `examples/end_to_end_examples/`.
- One change at a time. Keep what you show short.

**Steps**
1. In `examples/end_to_end_benchmark/<name>/`, `issues.yaml` must have `frozen` and `shasum -a 256` must match it. If not, stop and tell the user to run `/fix-workflow <name>`.
2. Run the `builder` agent in mode `propose`. Show the options, five lines each.
3. The user picks or edits one, and confirms they checked its source link.
4. Run `builder` in mode `draft`.
5. Run `abc-reviewer` in mode `change`, then `realworld-reviewer` in mode `change` (it also checks the record against the folder's `sources.md`). Merge their issues.
6. Take the user through the issues, save the decisions in `issues.yaml`, then run `builder` in mode `revise`. At most two revision rounds; anything left goes to the user.
7. Check the record by hand, because no schema code exists yet: named tasks exist; the trigger can fire before the target is done; weights sum to 1; affected and control lists are not empty; no control task is affected by any change in the file; ids are unique; changes do not contradict each other. Report anything that fails.
8. Show the final record. Only on the user's yes, fill `approved: {by: user, date}`.

Tell the user that nothing applies these records during a run yet: that code is not built.
