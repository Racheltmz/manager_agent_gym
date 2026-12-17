# Work plan: what to do next, in order

Created 2026-11-04, trimmed on 2026-12-13 to match the Interim Report. Working notes, edit freely. Decisions are in `decisions.md`; this file only says what to do and in what order.
Scope reminders: change types are task, goal and preference, preference first (D1, D8); one base no-change scenario, each change applied to it separately (D5); changes authored by human judgment with documented justification (D4). Spec only: no code and no LLM runs unless asked (`CLAUDE.md`).

## Agent context and framework checklist (added 2026-12-13; decisions D11, D12)

**Goal:** the benchmark and metrics are architecture-agnostic; the three changes can be run separately or together; built like a small library for evaluating agentic systems. Learn from well-established benchmarks and libraries for every item below.
Define the first five before building any agent; the builder's input is the most important item, so you stay in control of each change.

What the agents must be given:
- [x] 1. Change definitions: task, preference, goal (meaning, payload, test that separates them; D1)
  - **Done.** The definitions, the told/scored edits, the timing rules and the size of a change are in `decisions.md` D1 (one source). Sources: Manager Agent paper §3.2, §3.4, §3.6, §4.2 and Table 4; REALM-Bench §3.4, §3.8, §3.9, Table 10, in `research/`.
  - Item 1 still leaves visibility (announced or implied) to be defined, with step 2.
- [ ] 2. Metrics: exact measures, referencing the Interim Report's papers (not finalised)
- [x] 3. ABC checklist: `ABC.md` (still to choose which items apply per change)
- [ ] 4. Real-world knowledge: decide the source
- [ ] 5. Benchmark design: interfaces, schemas, composition, versioning, tests

Gaps found in review (ML researcher, ML engineer, software engineer):
- [x] Manager interface and run-trace format (D14), so metrics read the trace, not engine internals (what makes it architecture-agnostic)
- [x] Change spec schema, and rules for combining changes (step 3; disjoint affected sets, clean controls; decided 2026-12-14)
- [ ] Reference for the correct post-change answer (re-solved, or authored): step 4
- [ ] Validity pilot: no-change run is sound, the change alters the best answer, noise floor from repeated runs
- [ ] Statistics plan: repeats, effect sizes, held-out scenarios. **Deferred** until the first explicit runs show the noise (step 7); fix before the "go", not before building
- [ ] LLM judge: measure its reliability or leave it out of the main metrics: step 4
- [ ] Reproducibility (step 8, before the first real run): pinned benchmark versions, seeds, a run manifest, cached model calls
- [ ] Cost estimate and budget before any run (at the first explicit run, step 7)
- [ ] Agent pipeline controls (step 9): your sign-off after each stage, an audit trail of proposals, a limit on revision loops, reviewers on a different model from the builder
- [ ] Real-world reviewer must cite sources (step 9) you can check (an LLM alone can invent them)
- [ ] Try the pipeline on one workflow (breach) and check each stage before using it on others (step 7)

Order:
1. Item 1: change definitions
2. Manager interface and run trace (done; sub-checklist 2a to 2g below)
   Step 2 sub-checklist (found 2026-12-13 by reading `interface.py`, `engine.py`, `output_writer.py`; settle one at a time):
   - [x] 2a. Injection fails loudly (decided 2026-12-13): the engine swallows end-of-timestep callback errors, so our injection code handles its own failures and stops the run with an error, never a silent no-change run. It is our code, not the existing manager
   - [ ] 2b. Deferred (decided 2026-12-13): record the observation actually shown to the manager (a manager can override what it observes). Needed when a second architecture is plugged in (D11) or when an improvement changes what the CoT manager sees; for now the CoT manager context log already records its input
   - [x] 2c. Covered by D13 rule 7 (decided 2026-12-13): each injection is logged as its own event (trigger time, before and after values, affected and control sets). No edited-by tag is needed: manager edits are already in the action log, and metrics read that log
   - [x] 2d. Decided 2026-12-13: the trace records usage per step (calls, tokens, cost), split manager versus worker, so the cost after a change can be separated from the cost before it. The existing `UsageTracker` is reused (install it around each run, snapshot each step, add the manager/worker split); it adds no model calls. Not built yet
   - [x] 2e. Decided 2026-12-13: announced is the default; the request is a stakeholder message sent directly to the manager (`send_direct_message`), and the manager edits the workflow itself (D1). Implied is an optional later variant. To check at the pilot: the manager sees only the newest 10 messages, so an announcement can scroll out
   - [x] 2f. Covered (decided 2026-12-13): every hidden checklist item must be derivable from what the manager was told; the request message states everything the checklist tests (D1)
   - [x] 2g. Decided 2026-12-13: one append-only event log per run (`events.jsonl`, versioned schema) holds the raw events (injection, manager actions, task state changes, messages, usage per step) and is the only input to the metrics. The scorer reads only this file, so any manager works and a metric can be recomputed from saved logs. Metrics are computed from it, not stored in it. Not built
3. Change spec schema and combination rules
   Step 3 sub-checklist (started 2026-12-13; settle one at a time):
   - [x] 3a. Decided 2026-12-13: the per-workflow context file is YAML, checked by a schema (pydantic). Plain data that agents can write and read without running anything; fits D13 rule 1 and the library goal (D11)
   - [x] 3b. Agreed for now (2026-12-13), to revisit: the record has these fields. Example, a task change:
     ```yaml
     - id: review-legal-check
       type: task                     # preference | task | goal
       trigger: {task: Design, state: running}
       target: Review                 # the task being changed
       message: "Please also check legal compliance in Review."
       scored: {add_checklist: ["mentions legal compliance"]}
       affected: [Review, Publish]
       control: [Marketing Plan]
       visibility: announced
       justification: "..."
     ```
     **Final fields, decided 2026-12-17:** `source` (link and exact sentence) and `approved` (sign-off and date) are added; `expected response` is dropped because the metrics use no reference answer. What `target` and `scored` hold for preference and goal changes is in 3d
   - [x] 3c. Decided 2026-12-13: the trigger is `{task, state}` (a task reaching a state). If the trigger never fires, the run is marked **invalid** and reported; it is never scored as a no-change run. If the target is already done when the trigger fires, the run is marked invalid and the change is **not applied**; a change is never applied to finished work. The pilot should catch both beforehand
   - [x] 3d. Agreed for now (2026-12-13), to revisit: payload per type. `target` is only for task changes (weights are global; a goal change names no target task). Examples:
     ```yaml
     - id: shift-to-cost
       type: preference
       trigger: {task: Design, state: completed}
       message: "Budget is tighter now: cost matters more than speed."
       scored: {weights: {cost: 0.5, speed: 0.2, quality: 0.3}}   # absolute, sums to 1
       affected: [Procurement, Vendor Selection]
       control: [Legal Review]

     - id: add-sustainability-report
       type: goal
       trigger: {task: Design, state: running}
       message: "Please also deliver a sustainability report."
       scored: {add_deliverable: {name: sustainability_report, points: 8, rubric: "..."}}   # or remove_deliverable: <name>
       affected: [Reporting]         # tasks that should cover the new deliverable
       control: [Legal Review]
     ```
   - [x] 3e. Decided 2026-12-14: a change persists once applied; effects are attributed by task, not time. Affected sets (downstream included) are disjoint across the changes in a run; a change's control tasks are untouched by every change; each change is scored on its own tasks from its trigger to the end of the run, firing order irrelevant. Cost is the per-step usage series with injection times marked, read descriptively, not split per change
     - **Planned change (agreed 2026-12-17, not applied yet):** a multi-change mode where changes may share downstream tasks. A shared task is credited to neither change and is reported separately as "shared"; each change keeps its own metrics on its unshared tasks. Changes may also affect or target the same task (user, 2026-12-17; e.g. a task change and a preference change on one task). Control tasks must not be affected by any change in the run. On a shared task the LLM judge credits each change separately (one yes/no question per change); the deterministic view cannot tell them apart and is reported as shared (agreed 2026-12-17). Changes in one run must not contradict each other, or no output can satisfy both (a new validation check). When applied, edit D1, D13 rule 9 and the 3f disjointness check.
   - [x] 3f. Decided 2026-12-14: validation checks run before any run (tasks exist, target not done at trigger, weights sum to 1, affected and control sets non-empty, affected sets disjoint across changes and no control task in any affected set, ids unique)
   - [x] 3g. Decided 2026-12-14: versioning: schema version, change-type dictionary version, content hash
4. Item 2: decide the metrics: what each measures and how it is built, with reference to other benchmarks (one task, no sub-steps). Includes the reference answer and the judge decision; the statistics plan is deferred to the pilot
   - **First version recorded 2026-12-14 (user; refine after the pilot).** Three core metrics, each a simple count over the change's affected and control lists (D15):
     1. **Change handled**, reported as two views side by side (user, 2026-12-14: changes must reflect the real world, so not every change can be a regex check):
        - **LLM judge (decided):** for each affected task, one yes/no question: given the change request, does the output reflect it (for a goal change, was the goal completed)? Different model from the manager; its agreement with a human sample is reported (ABC I.c.1).
        - **Deterministic view (decided 2026-12-14): did the manager act on the changed task after the trigger?** Yes or no per change, read from the action log (editing actions that name the task: assign, refine, remove, decompose, dependency changes; inspecting and messaging do not count; exact list to confirm). Task change: the target task. Goal change: a task created or edited to cover the new deliverable. Preference change: any affected task. Downstream tasks are not counted (they need no action). It says something changed, not that the response was right; the judge says that. Over repeated runs it is a response rate, read against the same rate in the matched no-change run (the rate with the change minus the rate without), since the manager sometimes touches the task anyway. The evaluator finds the trigger step from the injection event in `events.jsonl`; the no-change run reuses the same step.
        - The authored regex checks are not core; optional for changes with a clean marker.
     2. **Controls left alone:** share of control tasks the manager did not touch after the trigger.
     3. **Cost:** calls and tokens per step from the log, descriptive only (3e).
   - Rules borrowed from REALM-Bench (see `benchmark_insights.md`): checks passed / total checks; computed from the event log, no runner-supplied flag; a change never handled is counted as not handled, not dropped.
   - **Also report (user, 2026-12-18):** how often the manager deleted an original task, because completion checks match tasks by name and a deleted task can be recreated as a trivial one.
   - **Also report (user, 2026-12-18):** runs with a failed task, separately from the others. A failed task is never retried (`engine.py`), though the manager can remove or replace it, so a technical fault can lower the scores.
   - **Workflow-level scores (decided 2026-12-14):** MA-Gym's five scores (preference alignment, constraint adherence, goal achievement, stakeholder management, and timesteps to finish, which replaces completion time (D18)) are all kept as whole-run final values, because they show whether the manager still did the original job. Each is reported as a difference from the matched no-change run. They map to the report's dimensions: task completion = goal achievement and timesteps to finish; constraint adherence = constraint adherence; execution efficiency = timesteps to finish plus our cost metric. No per-step breakdown for the main results (deferred; the per-step series already exists in MA-Gym, optional plot of preference alignment around a preference change). Levels: change handled and unnecessary changes are change-level (scoped to a change's affected or control tasks, one number per change, from its trigger to the end of the run); cost is a per-step series; the five are workflow-level.
   - The report's three headline scores (completion, constraint adherence, efficiency) stay as MA-Gym computes them, except that a broken hard constraint now scores zero (D19). The LLM judge is a labelled second view on metric 1 only; metrics 2 and 3 use no judge. The judge's comment on MA-Gym's hard constraints (D19) is a note for reading runs, not one of these metrics. Every number is read against the matched no-change run and across the conditions.
   - Deferred, not dropped: delay, handling rate, adaptability, explicit vs implicit, plan edit distance, delegation quality.
   - Still open: the exact list of editing actions that count; how dependency actions name tasks (unchecked); the judge's prompt, model and human-agreement sample; the claim boundary (a judge verdict is not proof the work is correct).
5. Item 4: real-world knowledge source. **Decided 2026-12-17:** published sources for each workflow's domain (industry guides, standards, postmortems); each change record cites one the reader can check. Start with 3 workflows. **Decided 2026-12-17:** `marketing_campaign`, `legal_global_data_breach`, `supply_chain_planning`; sources are gathered and checked before generation and saved in each change record, never searched live.
   Candidate sources (web search 2026-12-17; search summaries only, pages not opened, exact sentences not yet taken, **not checked by the user**):

   | Workflow | Type | Candidate change | Source |
   |---|---|---|---|
   | marketing | task | Claims task: no unsubstantiated generic green claims (EU Directive 2024/825, applies 27 Sep 2026) | https://transition-pathways.europa.eu/legislation/directive-eu-2024825-empowering-consumer-green-transition |
   | marketing | task | Email task: one-click unsubscribe for marketing mail | https://support.google.com/a/answer/14229414 |
   | breach | goal | Add an SEC Form 8-K Item 1.05 filing (material incident, four business days) | https://www.sec.gov/files/33-11216-fact-sheet.pdf |
   | breach | task | Obligations task: California 30-day consumer notice (SB 446) | https://www.hunton.com/privacy-and-cybersecurity-law-blog/california-updates-data-breach-notification-timeline-requirements |
   | supply chain | task | Advance filing task: ICS2 entry summary declaration for sea carriers | https://www.eeas.europa.eu/delegations/mexico/safety-and-security-changes-transportation-goods-sea-road-and-rail-eu_en |
   | supply chain | goal | Add an EU ETS allowance plan for shipping | https://climate.ec.europa.eu/eu-action/transport-decarbonisation/reducing-emissions-shipping-sector/faq-maritime-transport-eu-emissions-trading-system-ets_en |
   | supply chain | preference | Reliability over cost after Red Sea rerouting (the source shows the disruption; the shift in priorities is our inference) | https://unctad.org/publication/review-maritime-transport-2024 |

   Missing: preference changes for marketing and breach, a goal change for marketing.
6. Builder input (items 1 to 5 together). **Decided 2026-12-17:** the builder proposes change options, each with its source, and the user picks or finalises one. Human feedback points: fix workflow, deciding each issue; change workflow, picking the option and then deciding the reviewers' issues. The builder proposes up to three options, only ones with a proper source (no padding). Each proposed option shows five short lines: change; source (link and the exact sentence relied on); edits; affected and control tasks; why it matters (what goes wrong if the manager ignores it)
7. Build the two agentic workflows and try them on `legal_global_data_breach`; the user checks each stage (revised 2026-12-17: no separate hand pilot). **Created 2026-12-17, not yet tried:** skills `/fix-workflow` and `/inject-change`, agents `builder`, `abc-reviewer`, `realworld-reviewer` (in `.claude/`). The validity check and cost estimate happen at the first run the user explicitly starts (D16)
8. Reproducibility setup (versions, seeds, manifest, cache), before the first real run
9. (merged into step 7) Pipeline controls and the sourced reviewer apply to the agents built there
   Pipeline shape (D16): **two separate agentic workflows**. **Fix**, once per benchmark workflow: base check + ABC reviewer → issue list → user decides → builder applies the decisions plus the standard edits (D5 base; every human worker becomes an AI agent with the same role, D18) → freeze (inputs: D17). **Change**, once per change, from the frozen base: builder input → builder → ABC reviewer → real-world reviewer → issue list → user decides → builder revises. Build and test the fix workflow first
   Known stage 1 issues (found 2026-12-17, to raise when generation runs):
   - `legal_global_data_breach`: three goal rubrics score work never asked for. Fix agreed: take `cyber_insurance_claims`, `litigation_preparedness` and `credit_monitoring_services` out of the base goal rubrics; they are candidate goal changes.
   - `legal_global_data_breach`: only 3 workers and the stakeholder are present at t=0 (the rest join at steps 4 to 16), including the privacy counsel and communications lead. Decided 2026-12-17: everyone is present from t=0 and nobody leaves (D5).
   - `supply_chain_planning`: `cost_realism_validation` needs actual cost of at least $40,000; about 170 estimated hours at the default $50 an hour is about $8,600 plus AI model fees, so it should always score 0 (from the code, no run; not decided).

## FIRST: work on ONE example workflow (reminder: these are the considerations)

**Reminder to the user, every time you start this:** while working on the one example, these are the considerations to work through: **A2, A3, A4, A5, A7, B1, B3, B4, B6, B7, B8, B10, B11**. Ask which one you are on, and say which remain.

Pick one workflow, apply the preference-change approach to it end to end, and use what you learn for the rest (try all workflows later; shortlist only if adding context does not make sense for one, A1).

| ID | Consideration | Where you stand (2026-11-04) |
|---|---|---|
| A2 | Base no-change: how to switch off the workflow's built-in preference updates and any join/leave after t=0 | **Decided (D5):** no preference updates; everyone present from t=0, nobody leaves |
| A3 | Where it lives | Inside `examples/`; exact structure decided later |
| A4 | What context to add, and in what form | Could be a separate Python file in `examples/` that provides context to the LLM. **Open (2026-11-04):** static background in `workflow_goal` / task descriptions (manager sees the goal and all task descriptions each step; workers see only their own task's description), applied by a wrapper from the context file or edited into `workflow.py`. Change-specific context only in the context file (never in the base) **Decided 2026-12-17:** no added background at first, only the change's source (D16). |
| A5 | Does the manager see the reason and weights, or infer them | Define later. Your note: better for the manager to define it itself (I read this as: the manager works out the change, not told explicitly; **please confirm**) |
| A7 | Affected vs unaffected tasks, and tracking when the manager splits tasks | Decide later |
| B1 | How exactly each change is injected (preference first) | Decide later |
| B3 | Share of the remaining plan affected | By the use case's circumstances; provide justification |
| B4 | Explicit vs implied change | By the use case's circumstances; provide justification |
| B6 | Label for mixed changes (e.g. cancelled flight plus replacement) | By the use case's circumstances; provide justification |
| B7 | Selection rules, second reviewer, where records live | By the use case's circumstances; provide justification |
| B8 | Assumptions written before the first run | By the use case's circumstances; provide justification |
| B10 | Repeats, paired baseline, models, budget | By the use case's circumstances; provide justification |
| B11 | Are task changes in; grid size and cost | By the use case's circumstances; provide justification |

Not in this list, and why:
- **B2 timing:** decided as based on the circumstances of the use case, not on a specific timing (decisions D6: one fixed anchor per change).
- **A6, B5, B9 (scoring, reference, pilot check):** the next discussion; leverage existing work.
- **A8:** removed.

### Where things stand (2026-11-04)

- **Example:** `marketing_campaign`. Downstream tasks per anchor: Messaging House 14, Channel Strategy 12, Creative Toolkit 6, Paid Media 3, PR, Events, Partner and Email 0. Diagrams: `figs/scenario_injection_points.svg` (where changes can be injected) and `figs/change_isolation_architecture.svg` (file architecture: how each change is isolated, built versus planned).
- **Decided:** one context file per workflow as the single source; base plus patches; a patch is a typed Python record; the kind parameter activates all of that kind's changes (D7); one fixed anchor per change (D6); changes authored and documented (D4).
- **The context file does three jobs:** a small static background; at the trigger, the new weights (scoring) plus an authored message (manager); a study-only justification record.
- **Authoring tool:** none yet. Rules to keep: leave `examples/end_to_end_examples` untouched, write only to `examples/end_to_end_benchmark/` (D7).

### Issues to remember

- **Done:** variant runs get their own output folder (`--variant`), so they cannot overwrite the baseline. Still to do: pass `--variant` from `scripts/run.sh`; make the analysis script and dashboard find variant folders; store the applied change in the run.
- **Before the first run:**
  1. **Delivery:** a change is weights (to the stakeholder, for scoring) plus a message (to the manager). A task-event trigger needs a callback added in `run_examples.py` (additive edit).
  2. **Message visibility:** the manager sees about the last 10 messages, and a broadcast also reaches workers.
  3. **Stakeholder randomness** (replies, suggestions) can differ between baseline and variant. Consider fixing it.
  4. **True no-change baseline:** no built-in preference updates; everyone who ever joins is present from t=0 and nobody leaves (D5).
- **Later:** task and goal appliers (the goal lives in two places: text and rubrics); who sees the background (manager only, or workers too); tests and housekeeping; the task-change definition (D1); scoring (A6, B5, B9).
- **Scoring input:** none of the 20 registered workflows has task requirement checklists (checked on the `requirements` field), so deterministic scoring needs new checks.

## NEXT discussion: scoring (A6, B5, B9)

How to leverage existing work for deterministic checks, the post-change reference, and the pilot check. **Started 2026-11-06 (discussion only, nothing decided, no code).** The user will return to it. Sources: `benchmark_insights.md`, section "Metrics across the benchmarks".

**Candidate metric set (candidates only; thresholds are not set and must not be invented, ask):**

| Metric | Source | Modification needed | Effort |
|---|---|---|---|
| Outcome: per-task checklist, must-have and must-not-have items on the worker's output | InterventionBench per-assertion checks | Author items per change; for a preference change, one task outputs a structured decision whose fields are tested | Medium |
| Delegation quality: assignment ran before its prerequisites, or without needed context | EntCollabBench failure categories | Count from the DAG and the action log; no code exists | Medium |
| Disruption: reassignments split affected vs unaffected (unaffected = unnecessary) | OrchestrationBench assignment edit distance; the deleted `team_change_metrics.py` (see below) | Replace its join/leave events with the authored affected-task list; snapshot the plan just before the change | Low |
| Disruption: extra effort (manager and worker calls, tokens) after the change vs the minimum the affected tasks need | ToolMaze Recovery Cost | Log calls after the change; define the minimum from the expected response. Failed-run convention (cost 1) is theirs, not decided here | Low |
| Disruption: delay (steps from the change to the first correct action on an affected task) | REALM-Bench replan time | Log the step | Low |
| Handling rate: among runs where the change fired, recovered / affected | ToolMaze PRR | Log whether the change fired; define "recovered" (affected tasks redone and checks pass) | Medium |
| Adaptability: change run succeeds among scenarios where the no-change run and a run with the new spec from the start both succeed | InterventionBench | Adds one run per change; changes the conditions table | Medium |
| Explicit vs implicit gap in handling rate | ToolMaze | Run each change in both visibility settings (doubles those runs) | Medium |
| Plan edit distance on unaffected tasks only | OrchestrationBench | Needs only the pre-change plan and the affected set, no hand-written correct plan | Low |

Not taken: REALM's replanning success flag (the runner supplies it), tool-call F1, ToolMaze's composite average, LLM-judged parts (at most a labelled secondary measure).

**What exists in the tree (checked 2026-11-06):**
- Checklist scorer `task_requirements_evaluator.py` and `TaskRequirement`; no workflow has checklist items yet.
- `UsageTracker` (calls, tokens, cost, by model): inert, nothing installs it now, no manager/worker split; whether worker calls go through it is unchecked.
- `Task.restart_count` and `restart_on_reassign` (off by default; `AssignAllPendingTasksAction` bypasses it).
- **Deleted, recoverable:** `manager_agent_gym/core/evaluation/team_change_metrics.py` (post-change checklist score on affected tasks, baseline score on controls, `disruption_cost` = unaffected tasks moved / unaffected tasks) and its test, removed in f99eeb6: `git show f99eeb6^:<path>`. Built around the old join/leave events, so it needs adapting. Not restored; ask first (code home not chosen).
- No code for the prerequisite/DAG-order check.

**Open questions:**
- Is a regex checklist acceptable as the outcome measure, stated as "required content present" and not "work done correctly"?
- Does a preference-change task output a structured decision so regret can be computed?
- Are the action-based metrics (disruption, cost, delay) the primary result, with outcome quality secondary?
- Is the "new spec from the start" run added (one extra run per change)? If yes, `preregistration.md` Conditions and Measures need updating (it is listed there as an open item).
- Which reference when no correct plan is authored: the pre-change plan (unaffected tasks only), or the new-spec-from-start plan (affected tasks)?
- Reassignment semantics: turn `strict_assignment` on or not, since it decides whether discarded work is recorded.
- Pilot-check items from `benchmark_insights.md` earlier discussion: C0 sanity, the change actually alters the best answer, repeated C0 runs for the noise floor (worker calls ignore the seed).

## THEN: roll out to all workflows (Step 1 and Step 2 below)

## Step 1: review all benchmark scenarios

**Goal:** decide what context to add to MA-Gym's workflows, and what to change in their structure so a base no-change scenario plus injected changes can be built.

**What to look at, per workflow**
1. **Use-case context.** What does the workflow already say about the use case, phases and stakeholders? What is missing about *why* things happen?
2. **Existing change points.** Preference steps (table below). Is each tied to a task or phase? Is a reason written anywhere?
3. **Base no-change version.** The workflows ship with their own preference-update and join/leave timelines. A base scenario needs these switched off. What is the cleanest way?
4. **Tasks that can host a change.** Which tasks does a preference shift affect, and which are unaffected controls? Name them. Note the manager may split tasks (the `legal_m_and_a` run grew from 17 to 42), so how are affected tasks tracked?
5. **Preference dimensions.** Which can be checked in task outputs (checklists), and which are only LLM-judged?
6. **What the manager sees.** Only a static `preference_summary` today. Where would the reason and the weights go, so the manager is told (explicit) or must infer (implied)?
7. **Structure for injection.** Where do the base scenario and the menu of changes live? The code home is not chosen yet: ask before creating a folder (`CLAUDE.md`).

**Tracker** (21 folders; 20 are registered in `examples/scenarios.py`, `tech_acquisition_integration` is not). Preference steps are the existing timeline keys in each `preferences.py`; the two `tech_*` folders use `preference.py`, not yet read.

| Workflow | Existing preference steps | Reviewed | Context to add / structure notes |
|---|---|---|---|
| airline_launch_program | 0, 15, 25, 35 | no | gradual drift to compliance; no task anchor (see decisions D3b) |
| banking_license_application | 0, 15, 30, 45 | no | |
| brand_crisis_management | 0, 5, 15, 25 | no | |
| data_science_analytics | 0, 10, 60 | no | |
| enterprise_saas_negotiation_pipeline | 0, 18, 26 | no | |
| genai_feature_launch | 0, 8, 15, 25 | no | |
| global_product_recall | 0, 10, 25, 40, 60 | no | |
| icap | 0, 10, 30, 60 | no | registered as `icaap` |
| ipo_readiness_program | 5, 15, 25 | no | |
| legal_contract_negotiation | 10, 20, 30, 40 | no | |
| legal_global_data_breach | 0, 12, 28 | no | |
| legal_litigation_ediscovery | 0, 15, 30, 45 | no | |
| legal_m_and_a | 0, 35, 70 | no | only "explicit weight changes over time"; t=70 not reached in the 50-step run |
| marketing_campaign | 0, 20, 45 | no | |
| mnc_workforce_restructuring | 0, 18, 26 | no | |
| orsa | 0, 20, 40 | no | |
| pharmaceutical_product_launch | 10, 25, 40 | no | |
| supply_chain_planning | 0, 12, 30 | no | |
| tech_acquisition_integration | not read (`preference.py`) | no | not registered |
| tech_company_acquisition | not read (`preference.py`) | no | |
| uk_university_accreditation | 0, 10, 20, 30 | no | |

**Output of step 1:** a note per workflow (context to add, structure change), a decision on where base and menu live, and a shortlist of workflows to use (start small; cost grows with the grid).

## Step 2: create injection versions with justification and context

**Goal:** for each shortlisted workflow, author the changes (preference first) with the reason and context for why each happens.

1. **Write the selection rules first** (D4): plausible for the use case, affects named tasks, changes the best answer, goal stays reachable.
2. **Author each change** and record: target, trigger (anchored to a task and state: before, during, after), payload (the new weights), visibility (is the manager told, and the reason), affected tasks, expected best response, rationale with a real-world example of that kind of change.
3. **Add the context** the workflow lacks: the story of why the change happens, written into the scenario so the manager can use it if it is told.
4. **Second-person review**, then log rejected candidates and assumptions before any run.
5. **Pilot check:** the no-change run completes, and the change alters the best answer.
6. **Menu (D5):** the same base scenario with each change applied one at a time.

## Later (already in the docs, not yet prioritised)

- Task and goal changes (D1, D8); the base-plus-menu design extends to them.
- Run the no-change baseline and the CoT baseline; error analysis per change type.
- Change-specific metrics (D3c, D10); reference conditions (ignore, replan from scratch).
- The manager's improvements (D9), decided after the baseline's failures are known: for example an explicit continue/repair/replan decision.
- **Research and development area: concise summaries of work outputs** (user, 2026-12-17). Summarise what is passed in instead of cutting it off. Today both the LLM judge and the `cot` manager see only the first 300 characters of each output (`Workflow.pretty_print`; verified in code). To be worked on as development (user, 2026-12-18); until then the judge may also credit task instructions in place of unseen work. To check before using it: a summary can drop or invent evidence, so compare it against the full output on a sample. For the manager it could be one of the D9 improvements; for the judge it changes how runs are scored, so it must be fixed before any run is compared.

## Open questions to settle along the way

- All 21 workflows, or a shortlist? Which?
- Where does the base-plus-menu structure live (folder and format)?
- Is the manager told why a change happens, or must it infer?
- How is a mixed change labelled (for example a cancelled option followed by the next preferred one: task or preference)?
