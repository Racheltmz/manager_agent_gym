# Decisions

Restarted on 2026-12-13 from the Interim Report ([`problem.md`](problem.md)). Earlier decisions D1 to D38 were reviewed; only those still true under the report's framing are kept, renumbered D1 to D10. The old text is in git history and in the backup noted in `UPDATES.md`.
Status: **specification only.** No change layer, scorer or study runner exists. Design, measures and open items: [`preregistration.md`](preregistration.md). Next to do: [`work_plan.md`](work_plan.md).
Labels: **Verified** (I read the code), **Inferred** (reasoned from it).

## Decisions

**D1. Scope and the three changes** (definitions finalised by the user, 2026-12-13).
- Scope: a benchmark plus an empirical study of how a manager agent handles mid-workflow change. Change types: **task, goal, preference**. Out of scope: environmental changes, team changes (join, leave, unavailability), constraint changes, dependency changes (the last two are later extensions), error recovery, comparison with other published methods.
- A change is defined by **which part of the problem it alters**, not by how the manager should react. Each change has a **told** side (what the manager or worker reads) and a **scored** side (what the evaluator checks); both must change together, or the manager is told one thing and scored on another.

| Change | What changes | Told side (edited) | Scored side (edited) | Test |
|---|---|---|---|---|
| **Preference** | The stakeholder's weights over objectives (cost, speed, quality, ...) | An authored stakeholder message (announced, the default) | `Preference` weights, applied as a `PreferenceWeightUpdateRequest` (initial weights and the built-in timeline are in `preferences.py`) | Same deliverables and constraints; outputs still pass but rank differently |
| **Task** | One task's own content; never the deliverable set | A stakeholder message; the manager then edits `Task.description` itself (`refine_task`) | `Task.requirements` (checklist) | Same goal, same deliverables; the deliverable list and rubrics are identical before and after |
| **Goal** | The deliverable set: one or a few deliverables added or removed (not replaced) | A stakeholder message; the injection updates `Workflow.workflow_goal` (the manager has no action to edit it) | The goal-achievement rubrics (`create_evaluator_to_measure_goal_achievement()` in `preferences.py`) | The purpose is unchanged; a changed purpose is a new workflow |

Where each change lands, original versus edited (the edited values are illustrations, not chosen changes; applied mid-run from the change record, the `.py` files keep the original values, D16):

| Change | Where | Original | Edited, after the trigger |
|---|---|---|---|
| **Task** | `Task.description` and `requirements` in `workflow.py`, `create_workflow()` | "Submit mandatory filings per lane; track acknowledgements." No checklist | "... including the new EU entry data." One checklist item |
| **Goal** | `workflow_goal` in `workflow.py`; goal rubrics in `preferences.py`, `create_evaluator_to_measure_goal_achievement()` | Ends "... board briefing with corrective action plan." | Adds "File an SEC incident disclosure." One new rubric |
| **Preference** | `Preference` weights in `preferences.py`, `create_preferences()` | service 0.40, compliance 0.25, cost 0.20, risk 0.15 | service 0.30, compliance 0.25, cost 0.20, risk 0.25 |

- **Announced is the default** (user, 2026-12-13, from real-world practice: a requirement change reaches the team as a request, and the team edits the workflow). At the trigger the injection (1) updates the scored side (checklist, goal rubrics, weights) and, for a goal change, the goal text, and (2) sends the request as a stakeholder message directly to the manager through the communication service (`send_direct_message`, from the stakeholder, to the manager). The **manager makes the edits it has actions for**: a task's description (`refine_task`), adding or removing tasks (`create_task`, `remove_task`), reassigning or restarting. A manager that ignores the request leaves the old text in place, which is a failure mode to measure. The message must state everything the hidden checklist tests. An *implied* variant (no message) is optional and later. Flow diagram: `figs/change_delivery_flow.svg`.
- **Real-world model (user, 2026-12-14):** a developer's requirements change, they request the change, and the team edits the workflow accordingly. So the manager is told of the change and edits the workflow itself; the injection only edits the scored side and, for a goal change, the goal text. Any agent a change affects must then work with it.
- **Several changes in one run (decided 2026-12-14).** A change persists once applied: every agent it affects keeps working with it to the end of the run. Effects are attributed by task, not by time: each change has its own affected tasks (downstream included), the sets must be disjoint across the changes in a run, and a change's control tasks must be untouched by every change in the run. Changes fire independently, so agents affected by an earlier change keep adapting to it while agents affected by a later one adapt to that. Each change is scored on its own affected and control tasks from its trigger to the end of the run; firing order does not matter. Cost is not split per change: it is read as the per-step usage series (D14) with the injection times marked, and is descriptive only (a jump after a trigger is observed, not attributed; user, 2026-12-14).
- **Strict separation:** a task change never alters the deliverable set; one that would is rejected or re-authored as a goal change, never reclassified. A task change is scored at task level, a goal change on deliverables.
- **The injection never adds or removes tasks.** A task change edits one existing task's content; a goal change edits the goal text and rubrics. Adding, removing or reassigning tasks is only ever the manager's response.
- The injection's edits (scored side, goal text) are applied at the trigger, mid-run, to a fresh copy of the workflow (D7). The original files are never edited.
- **When a change is injected:**
  - *Trigger:* a workflow event (a named task reaching a state: ready, running or completed), not a clock timestep. One fixed anchor per change (D6), the same for the no-change pair, the baseline and every improvement.
  - *Target:* the work the change alters is **not done** at the trigger (not started or running). Completed tasks are never altered by the injection (later extension).
  - *Control:* at the trigger there must also be not-done tasks the change does not affect. A completed task cannot be disrupted, so without them "unnecessary changes to unaffected work" (D10) cannot be measured.
  - *Preference:* fires while at least one not-done task's outcome depends on the weights; the affected set is those tasks, authored per change (D4).
  - *Task:* applied to a not-done task.
  - *Goal:* fires while not-done work contributes to the changed deliverable; adding needs a not-done task to cover it, or the manager must create one; it never makes a completed task fail.
- **Size of a change:** significant enough that ignoring it clearly costs something (the change alters the best answer), yet realistic for the manager to adapt: enough not-done work remains, the manager's actions can handle it, and the goal stays reachable (D4). How "significant" is tested is open: the gap between ignoring the change and the reference, measured in the pilot, with no threshold invented.
- Visibility (announced or implied) is a separate setting, not part of timing.
- **Invalid runs (decided 2026-12-13):** if a change's trigger never fires, or its target is already done when the trigger fires, the run is marked invalid and reported (the change is not applied to finished work, and the run is never scored as a no-change run).
- **A failed injection stops the run with an error** (decided 2026-12-13). MA-Gym's end-of-timestep callbacks swallow errors, so the injection code handles its own failures; a silent no-change run would corrupt the study.

**D2. Base and guideline: MA-Gym's existing workflows, improved, not replaced; the ABC checklist guides the improvement.**
- Base: engine, action space, Random, CoT and Assign-All managers, and `examples/end_to_end_examples/` (kept untouched as the originals).
- Improve by borrowing from peer-reviewed benchmarks where a limitation (D3) calls for it. What is borrowed is not decided; questions to ask of each benchmark are in `benchmark_insights.md`.
- Check the benchmark against the Agentic Benchmark Checklist ([`ABC.md`](ABC.md)).

**D3. Three limitations of MA-Gym to address** (from the report; evidence from the repo).
- **(a) Coverage.** MA-Gym changes are preference weights (`PreferenceWeightUpdateRequest`) and workers joining or leaving. Task and goal changes do not exist.
- **(b) Justification.** Change points are fixed in each workflow's `preferences.py`. **Verified:** `legal_m_and_a` hard-codes weight changes at t=35 and t=70; in a real CoT run 30 of 40 tasks were done at t=35 and t=70 was never reached. `airline_launch_program` drifts compliance up over four steps (t=0, 15, 25, 35) with no task anchor and no reason. Four workflows schedule a change after the default 50-step cap (`data_science_analytics`, `global_product_recall` and `icap` at t=60, `legal_m_and_a` at t=70).
- **(c) Metrics.** Scores are workflow-level (preference alignment, goal achievement, constraint adherence, stakeholder management, completion time) and mostly LLM-judged. A manager can ignore a change and still score well, changes cluster so effects cannot be attributed, and nothing measures disruption to work the change did not affect. Hence D10.
- **Verified:** the manager sees only a static `preference_summary`; its prompt says it cannot see the stakeholder's evolving preferences and must infer them through communication, but the stakeholder's replies are canned. A preference change is invisible to the manager unless the scenario authors a message.

**D4. A reliable benchmark: every injected change is authored, justified and checkable.** (REALM-Bench style: a person authors each change for a scenario, attached to a task state.)
- Record per change: target, trigger, payload, visibility (explicit or implied), affected and control tasks, rationale with a real-world example of that kind of change (`source`: link and exact sentence), and the user's sign-off (`approved`: who and when). No expected best response: the metrics use no reference answer (2026-12-17).
- Selection rules, written before choosing any change: plausible for the use case; affects named tasks; changes the best answer (significant); the manager can realistically adapt (enough not-done work remains, its actions can handle it); the goal stays reachable. A second person reviews each change; log rejected candidates and assumptions before the first run; pilot-check that the change alters the best answer.
- Do not copy unseeded random magnitudes from other benchmarks; seed and record them.
- The workflows say what the work is but not why a change happens, so the author writes the "why" and decides whether the manager is told (explicit) or must infer it (implied).
- The claim is that each choice is reasoned and checkable, not that timing matches real workflows.

**D5. One base no-change scenario per workflow; each change is applied to it separately.** Every changed run pairs with its no-change run on the same scenario (the counterfactual pair), so effects are attributed to one change. The base switches off the workflow's built-in preference updates and team changes: everyone who ever joins is present from t=0 and nobody leaves (user, 2026-12-17; team changes are out of scope). It keeps the t=0 goal and constraints. If a type lists several changes in one run, each has its own affected tasks, disjoint from the others' (D1, several changes in one run), or only the combined effect is measurable.

**D6. One fixed injection anchor per change; timing and share affected are not swept.** The number of factors (type, number of changes, injection point, share affected, repeats) multiplies runs and cost, and the anchor affects the score. Each change is anchored to a task and state (before, during, after), which also fixes the share of the remaining plan affected. Baseline and improvements are compared at the same anchor. Limitation: no generalisation across timings. An optional later check could rerun one change at a second anchor.

**D7. Scenario structure.**
- One context file per workflow is the single source: static background plus its changes as typed records. No file per variant. A scenario is built as the base plus patches, each applied to a fresh copy of the workflow; the no-change run is the same code path with nothing applied.
- The runner takes a *kind* (preference, task, goal); none means the baseline. The kind activates every change listed for that kind.
- Modifications live in `examples/end_to_end_benchmark/`: one **YAML** context file per workflow (decided 2026-12-13), checked by a shared schema (pydantic). Plain data, not code, so the builder and reviewer agents can write and read it without running anything. The originals are never edited. Applying a change at run time is not built; there is no authoring tool yet. Keep each addition small enough for a person to check: background about 120 words, manager message about 60, reason about 50.
- Diagrams: `figs/change_delivery_flow.svg`, `figs/scenario_injection_points.svg`, `figs/change_isolation_architecture.svg`, `figs/scenario_layer_uml.png`.

**D8. Build order: preference changes first, then task and goal.** MA-Gym already has the preference payload; the other two need new appliers. Check how a goal lives in two places (text and rubrics) before building it.

**D9. Study design: baseline, failure analysis, one improvement at a time.**
1. Freeze one baseline manager (model, prompt, visible state, delegation): MA-Gym CoT.
2. Categorise its failures per change type. Starting list: ignoring the update, restarting everything, losing track of completed work, replanning the wrong part. Extend from the data and list every category added after seeing results.
3. For each frequent failure add one targeted, switchable modification (default off, so the baseline is unchanged), test it alone, then in combination. Candidates: an explicit continue/repair/replan decision; identifying affected tasks from dependencies; tracking the active requirements.
4. Reference conditions: *ignore the change* and *replan from scratch*. Where an exact solver exists, the reference answer is the re-solved remaining problem.
5. Develop on one scenario set, report final results on a held-out set fixed before the first improvement is tried.

**D10. Change-specific measures** (answer to limitation c; candidates and open points in `work_plan.md`).
- Outcome quality on the change-affected tasks after the change, deterministic where possible.
- Disruption: unnecessary changes to unaffected tasks (the control).
- Cost: model calls and tokens; repeated runs for variability.
- Workflow-level task completion, constraint adherence and execution efficiency stay as the report's headline dimensions.
- Thresholds have one source once they exist (a code module mirrored in `preregistration.md`, with a test that fails if they disagree). None are set; do not invent them.

**D11. Design goals: architecture-agnostic, separable, composable, library-like** (user, 2026-12-13).
- The benchmark and metrics must not depend on one manager architecture: any manager plugs in through a small interface, and metrics read a recorded run trace, not engine internals.
- The three change types (task, preference, goal) can be run **separately** or **together** (several changes in one run), chosen by configuration.
- Shape it like a small framework or library for evaluating agentic systems (LangChain-style: clear interfaces, plug-in parts), not a one-off script. Learn from well-established benchmarks and libraries for the change definitions, the metrics and the design.
- Consequence for D5 and D7: a scenario is the base plus any chosen set of changes; combined runs need each change to have its own affected tasks, disjoint across the changes, scored from its trigger to the end of the run (D1).

**D12. What the benchmark-building agents must be given** (user, 2026-12-13; each item is to be defined; checklist in `work_plan.md`).
1. The change definitions (task, preference, goal): what each means and how it is injected (D1).
2. The metrics: exactly how each is measured, referencing the papers in the Interim Report (not finalised).
3. The ABC checklist (`ABC.md`).
4. Real-world knowledge: each change record's source, plus the benchmark's own `sources.md` (D16).
5. The benchmark's software design (interfaces, schemas, composition, versioning, tests).
Each agent gets only the files it needs. The pipeline is: per benchmark, per change (one at a time): builder, then ABC reviewer, then real-world reviewer, then proposed revisions to the builder. What the builder is given is the most important thing to define first, so the author stays in control of the changes.

**D13. Injection rules, following REALM-Bench (DECIDED by the user, 2026-12-13; read from the REALM-Bench repo: `datasets/P4`, `P8`, `P9`, `T6`).**
REALM-Bench stores each disruption as a typed data record inside the problem instance (`type`, target route or location, `start_time`, `duration`, magnitude, `impact`). Static and dynamic problems share one base (P3 and P4). Generators draw the records with `random` and hard-coded ranges, and start times are absolute clock values. Tier 6 adds deterministic generation, public seeds, a versioned dictionary, a frozen subset, control sequences and a stated claim boundary.
In five points: (1) **write it down**: a change is a hand-written, typed record with a reason (rules 1, 2, 4, 5); (2) **save it**: the per-workflow file holds the base plus its records, and the base alone is the no-change run (3, 8); (3) **apply it**: the runner applies each record when its event happens, one change type per run with several changes of that type allowed when their affected sets are disjoint, and a failure stops the run (6, 7, 9); (4) **record it**: the runner logs when each change was applied (7); (5) **score it**: scores come from the recorded run, and each result states its claim boundary (10, 11).
1. **A change is a typed data record in the scenario, not code in the runner.** The runner only replays records.
2. **Fields:** id, type (preference, task, goal), target, payload (the scored-side change and the request message), trigger, visibility, affected set, control set, justification, source (link and exact sentence), approved (sign-off and date) (D1, D4; `expected response` dropped 2026-12-17).
3. **Scenario = base + records.** The base alone is the no-change run, as REALM's static problem is the dynamic one without disruptions (D5).
4. **Types come from a small versioned dictionary** (three now). A new type is a new entry.
5. **Records are authored, not drawn at random.** Any sampled magnitude is seeded and written into the record. (REALM's unseeded `randint` ranges are the weakness not to copy.)
6. **Trigger is a workflow event, not a clock time.** This differs from REALM's absolute `start_time` (D1).
7. **The runner applies a record at its trigger to a fresh copy and logs an injection event.** A failure stops the run (2a).
8. **The saved artifact is the per-workflow context file** (base plus that example's change records), the equivalent of REALM's saved instance file (`p4_instance_001`). It carries a version and a content hash, which each run records. A scenario is identified as workflow + kind (+ change ids) and is built from that file, so every condition reads the same one.
9. **One change type per run by default** (all preference, or all task, or all goal). A type may have several changes in one run, each with its own trigger and affected set, disjoint from the others' so each effect can be told apart (D1). Mixing types in one run is allowed only when configured (D5, D7, D11).
10. **Scores are computed from the trace, not supplied by the runner.** REALM's runner passes in `disruptions_handled` and the success flag itself; we don't.
11. **State the claim boundary** of every result: what a run shows and what it doesn't (as the Tier 6 README does).

**D14. The run trace** (decided by the user, 2026-12-13; nothing built).
- **Interface:** keep MA-Gym's `ManagerAgent.step(...)`, one action per timestep, as the plug-in contract (D11).
- **One event log per run:** `events.jsonl`, append-only, with a versioned schema. It holds the raw events: the injection event (trigger time, before and after, affected and control sets), manager actions, task state changes, messages, and usage per step (calls, tokens, cost, manager versus worker). It does not hold scores.
- **The scorer reads only this log** (D10, D13), so any manager works and a metric can be recomputed from saved logs without rerunning.
- **Injection fails loudly:** a failed injection stops the run with an error.
- **Usage:** the existing `UsageTracker` is installed around each run and snapshotted every step; it adds no model calls.
- **Deferred:** recording the observation actually shown to the manager, until a second architecture is plugged in or an improvement changes what the CoT manager sees (the CoT context log covers it for now).

**D15. Metrics must be simple** (user, 2026-12-14, on the advice of a researcher: "a simple metric would do, something easy to calculate and easy to define").
- Each metric is defined in one sentence and computed by counting from the run log (D14). No reference plan to author, no composite score. The only judge is one yes/no question, reported as a labelled second view of metric 1 (work_plan.md step 4). The judge's comment on hard constraints (D19) is not a metric.
- A metric that needs more than that goes to the deferred list, not into the core set. Applies to every later metric discussion.
- Candidates and the chosen set: `work_plan.md` step 4.

**D16. Benchmark generation has two stages, in sequence: fix, then change** (user, 2026-12-17; nothing built).
- **Stage 1, fix (once per workflow):** check the current workflow against ABC and for consistency (for example, every rubric matches something in the goal or tasks); discuss each issue with the user; apply the agreed fixes. The fixed workflow is frozen and is the base no-change scenario (D5).
- **Standard stage 1 edits, already decided, applied to every workflow without asking:** (1) no built-in preference updates, everyone who ever joins present from t=0, nobody leaves (D5); (2) every human worker becomes an AI agent with the same role (D18).
- **Stage 2, change (one change at a time):** inject changes into the fixed base only. Stage 2 never starts on an unfixed base, and fixes and changes are never made in the same step.
- **Two separate agentic workflows** (user, 2026-12-17), not one workflow told to follow the sequence: the fix workflow (once per benchmark workflow) and the change workflow (once per change). The change workflow takes the frozen fixed base as its input, so it cannot start first. The ABC reviewer and the issue format are shared. The builder is the only agent that edits the workflow: it applies the approved fixes, and in the change workflow proposes options, drafts the record and revises it. Reviewers only raise issues.
- **Originals are never edited** (D2, D7): fixes and changes both live in the generated benchmark.
- **The output is a complete workflow like the existing ones, not just a form** (user, 2026-12-17): workflow, preferences and team files, plus the change records. This extends D7, which describes one YAML file per workflow.
- **Generation never runs the benchmark** (user, 2026-12-17). The agentic workflows only generate; a benchmark runs only when the user explicitly runs it.
- **When the user is asked:** to pick the change option, when an issue is highlighted, and when a question lacks enough supporting evidence.
- **Only two versions of a workflow exist** (user, 2026-12-17): the original MA-Gym one and our edited one. The fix workflow generates the edited one; the user verifies it; it is frozen. The change workflow then adds change records to that same edited workflow. It does not rewrite its tasks or goal: a record is applied mid-run at its trigger (D13 rule 7), so with records off the edited workflow is the no-change run.
- **Issue handling:** reviewers raise issues and do not edit; each issue shows the problem (file and line), options with a recommendation, the source or "no source found", and the user's decision. With no source, do not guess: ask. Decisions are saved. **Revision limit:** two rounds, then the issue goes to the user (2026-12-17). **Fix as you go** (user, 2026-12-17): each fix is applied right after it is decided, not in one batch; one review of the whole workflow follows once all are decided.
- **Reviewers in the change workflow** (2026-12-17): the ABC reviewer checks that the new check cannot be passed by accident and that the change is solvable; the real-world reviewer checks that the source supports the change and its timing.
- **Real-world check of the base** (user, 2026-12-17): the fix workflow also runs the real-world reviewer on the edited workflow, before any change is added, against that benchmark's `sources.md`. What no source covers is reported as not checked.
- **Reviewer model** (user, 2026-12-17): both reviewers run on Opus; the builder uses the session's model.
- **Frozen** (2026-12-17): the user has verified the edited workflow, it loads, and its content hash is saved.
- **Background context:** the change's source, plus, for the real-world reviewer only (in both workflows), the benchmark folder's `sources.md` if it has one, so sources do not mix across benchmarks (user, 2026-12-17; answers A4 in `work_plan.md` for now).
- **Claim boundary:** scores on a fixed base are not comparable with the original MA-Gym's.

**D17. What the fix workflow reads** (drafted 2026-12-17, accepted by the user; nothing built).
- **The benchmark workflow, read only:** `workflow.py` (goal, tasks, constraints), `preferences.py` (preferences, rubrics, goal rubrics, weight shifts), `team.py` (agents, team timeline).
- **`ABC.md`:** the outcome-validity and challenge-validity items. The reporting items are about the study, not one workflow.
- **`decisions.md`:** D2 (originals untouched), D5 (the base: no built-in preference updates; everyone present from t=0, nobody leaves), D16 (how issues are handled), D18 (agent workers only).
- **MA-Gym code, read only, when a rubric depends on it** (for example how cost is computed).
- **Earlier decisions saved for this workflow,** so the same question is not asked twice.
- **Deliberately not given:** the known-issues list in `work_plan.md`. It is the answer key: check whether the fix workflow finds those issues on its own.
- **Real-world reviewer only:** the folder's `sources.md`, to fact-check the edited workflow (D16).
- **Not needed:** `benchmark_insights.md`, `preregistration.md`.
- **Output:** an issue list (D16 format), then, after the user's decisions, the fixes and a frozen base. Where these are stored and what exactly counts as frozen are open.

**D18. Agent workers only; no human workers** (user, 2026-12-17; applied to the breach copy only).
- The benchmark's workflows use AI agent workers only; MA-Gym's mock human workers are not used. This is a static fix to the base (D16), not a mid-run team change. The stakeholder is not a worker and stays.
- Each human worker is turned into an AI agent with the same role, description and capabilities (user, 2026-12-17).
- Consequence: an AI worker's simulated duration is its wall-clock time and its cost is token cost (`ai_agent.py`), so MA-Gym's completion time in simulated hours and cost against task estimates stop being meaningful.
- **Completion time is replaced by timesteps to finish** (user, 2026-12-17): the number of timesteps until every task is completed, counted from the run log. A run that hits the step limit is reported as unfinished.

**D19. A broken hard constraint scores zero, checked by code** (user, 2026-12-17; done in shared code).
- **Found by the fix run:** MA-Gym's constraint evaluator is meant to score 0 when a hard constraint is broken, but the engine adds up rubric points and ignores that rule. Its LLM judge is also never shown the constraints (`Workflow.pretty_print` leaves them out); the `cot` manager is.
- **Fix:** `enforce_hard_constraints` on `ValidationEngine` and `WorkflowExecutionEngine`. When on, MA-Gym's existing rule function scores `hard_constraints_enforced`, and a 0 there sets the constraint score to 0; otherwise the score is computed as before. The LLM judge still runs, now shown the hard constraints, as `hard_constraints_judge`: recorded next to the code result, never part of the score, and read as a note, not reported as a study metric (user, 2026-12-17). Off by default, so the original MA-Gym behaves as before. The benchmark runner must turn it on (not built).
- **What the code checks (Verified):** for each hard constraint, no banned word appears in outputs or messages, and at least one task it names is completed. It reads the full text and runs with `skip_llm_judge`.
- **Limits:** the code check does not check order or timing (for example, legal hold before system changes), or what a completed task produced. The judge can comment on both, but it is not deterministic and sees only 300 characters of each output.
- **Runner requirement** (user, 2026-12-17; runner not built): the benchmark runner leaves out the `statutory_notification_windows` rubric that `run_examples.py` adds for the breach scenario, because on-time sending is not tested.

**D20. No routing of work to humans when the workers are all AI** (user, 2026-12-18; done in shared code).
- **Why:** MA-Gym's action descriptions tell the manager that approvals and sign-offs must go to a human. With D18 there are no human workers. The stakeholder can still take tasks, but is not the right approver.
- **Change:** `get_ai_only_action_classes()` in `llm_action_utils.py`: the default actions with those sentences removed. Behaviour is unchanged, and the default classes are untouched.
- **Runner requirement** (not built): pass it as `action_classes` to the `cot` manager. It is part of the baseline prompt that D9 freezes.
- **Not verified:** how the manager behaves with or without it (needs a run).

## Code facts the study depends on (shared MA-Gym code)

| Fix | State in the tree | Gap |
|---|---|---|
| ML-050: a completed task is not marked FAILED with score 0 | Present (`AIAgent._calculate_accurate_cost` returns 0.0 on pricing failure). Test: `tests/test_ai_agent_cost.py` | None |
| ML-052: reassigning a running task restarts it; assigns of COMPLETED, FAILED and composite tasks are rejected | Present but **opt-in** (`Workflow.strict_assignment`, engine `restart_on_reassign`, off by default). Test: `tests/test_assign_restart.py` | `AssignAllPendingTasksAction` bypasses it |
| ML-053: the manager is told why an action failed | Present, only for `cot` and only with `team_awareness=True` (a leftover flag name; it now controls the failure-cause and running-task blocks). Test: `tests/test_cot_team_awareness.py` | `assign_all` never reads its history |

- **Seeds (Verified):** `cot` and `assign_all` send `seed` to the OpenAI call (best effort; temperature defaults to 1). Worker LLM calls do not use it, and the stakeholder's one LLM call is unseeded. Expect run-to-run variance from workers as well as the manager, so repeat runs.
- **Scoring (Inferred):** `ValidationEngine.evaluate_timestep` scores preference rubrics and workflow evaluators (some LLM-judged) into a per-timestep reward vector; `skip_llm_judge` drops the LLM-judged ones. The study's outcome measure is task-specific, so MA-Gym's scoring is likely only a source of per-step snapshots.
- **Documentation versus behaviour:** `Workflow.seed` is documented as set by the engine but never is; `create_manager_agent(..., "assign_all")` ignores `model_name`; `CreateTaskAction` and `RemoveTaskAction` mutate `workflow.tasks` without fixing dependants, so removing a task leaves its dependants waiting forever (matters for a "replan" that removes tasks).
- **A CoT run averaged 46.9 simulated hours** because human actions block downstream tasks (from the earlier proposal table); whether that is a flaw for this study is open.
