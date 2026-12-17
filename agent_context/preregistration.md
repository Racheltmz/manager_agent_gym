# Preregistration: how a manager agent handles mid-workflow changes

Written **before any run**. Specification only: no scenario, code or result exists. Companion to [`decisions.md`](decisions.md) (design) and [`problem.md`](problem.md) (problem and questions). Frozen when the user gives the "go"; after that, changes are dated amendments at the bottom.
Restarted on 2026-12-13 from the Interim Report. The earlier versions (agent-loss thresholds; the three-type environmental/preference/goal draft) are in git history.

## Questions

See [`problem.md`](problem.md): RQ1 baseline failure modes per change type; RQ2 which training-free improvements help, for which type; RQ3 cost in model calls and tokens.

## Setting

- **Benchmark:** MA-Gym's workflows with a change layer (decisions D2 to D7). **Change types:** task, goal, preference.
- **Fixed:** the baseline manager once frozen (model, prompt, visible state, delegation); cheap model tiers.
- **Out of scope:** environmental changes, team changes, error recovery, comparison with other published methods.

## Conditions

| ID | Condition | Role |
|---|---|---|
| C0 | No change | Control: the manager's behaviour without a change |
| C1 | Ignore the change | Lower reference |
| C2 | Replan from scratch | Reference that wastes completed work |
| C3 | Baseline manager (MA-Gym CoT) | The system whose failures are analysed |
| C4.n | Baseline plus one targeted improvement (n = 1, 2, ...) | Tested alone first, then in combination |
| REF | Re-solved remaining problem under the new objective | Reference answer, where an exact solver exists |

Candidate improvements (a list of candidates, not a commitment): an explicit continue/repair/replan decision; identifying affected tasks from dependencies; tracking the active requirements. Each is added only for a failure mode that is frequent in C3.

## Factors

- **Change type:** task, goal, preference.
- **Explicitness:** change stated to the manager, or only implied.
- **Not varied** (decisions D6): timing and share of the plan affected; each change has one authored anchor.

## Method

As decisions D9: freeze the baseline; categorise C3's failures per change type (starting taxonomy: ignoring the update, restarting everything, losing track of completed work, replanning the wrong part; list every category added after seeing results); one targeted improvement per frequent failure, alone then combined; develop on one scenario set and report on a held-out set fixed before the first improvement.

## Measures

- **Change-specific (first version, decided 2026-12-14; defined in `work_plan.md` step 4, D15; refine after the pilot):**
  1. **Change handled**, two views side by side. *Deterministic:* did the manager act on the changed task after the trigger (yes or no per change, from the action log; over repeated runs a response rate, read against the matched no-change run). *LLM judge:* one yes/no question per affected task, whether the output reflects the change (a different model from the manager; agreement with a human sample reported).
  2. **Controls left alone:** the share of control tasks the manager did not touch after the trigger.
  3. **Cost:** calls and tokens per step, read from the log, descriptive only.
  - Repeated runs, with the spread reported, not only the mean. All computed from `events.jsonl`; a change never handled counts as not handled.
- **Workflow-level (the report's headline dimensions):** task completion, constraint adherence, execution efficiency.
- A per-run trace: the change event, each manager decision, which tasks the change affected.

## Open items (to fix before the "go")

None of these has a value yet; do not invent them while building: ask.

- The definition of a task change and its test against goal changes (decisions D1).
- Which workflows the study uses, and the development and held-out split.
- The assumptions behind each chosen change and anchor, with its justification (decisions D4), written before the first run.
- Metrics are a first version, not final: refine after the pilot (`work_plan.md` step 4). Open inside it: the list of editing actions that count; how dependency actions name tasks; the judge's prompt, model and human-agreement sample; the claim boundary (a judge verdict is not proof the work is correct).
- Which tasks are affected versus controls for each change (authored per change, `work_plan.md` step 6).
- What is borrowed from other peer-reviewed benchmarks and how it maps onto MA-Gym.
- Whether the "new specification from the start" run is added as a reference (see `work_plan.md`).
- Number of repeated runs per condition; manager and worker models; the run grid and its cost.
- What counts as a "frequent" failure (cut-off for adding an improvement) and a "helpful" improvement (minimum gain, interval or test).

## Thresholds (single source of truth)

None yet. When set they live in one code module, mirrored here, with a test that fails if they disagree.

## Assumptions (to be frozen at the "go")

- A change is applied to a task that is not yet done (not started or running); a task change alters only the task's own content. Reason: requirements are usually revised while work is under way and dependency changes are harder to score. This is an assumption; how often each state occurs is unmeasured.
- Workflows use AI agent workers only: each of MA-Gym's mock human workers is turned into an AI agent with the same role (decisions D18). Completion time in simulated hours is replaced by timesteps to finish.
- One line per assumption: what is assumed, why it is reasonable, and the source if there is one.

## What would change my mind

- If the baseline already handles a change type well (small gap to the reference), report that and drop the improvement study for that type; it is a finding.
- If a failure mode is a scoring artefact, name it as one.
- If the no-change condition (C0) scores poorly, the scenario or manager setup is broken: fix it before reading any change result.

## Cost

Fixed at the freeze, once the scenarios exist. Estimate by building the real prompts and counting tokens without calling a model; state calls and dollars before the "go". No run is made before then.

## Amendments

- 2026-12-13, before any run: restarted from the Interim Report. Change types are now task, goal and preference (environmental dropped); timing is not a varied factor.
