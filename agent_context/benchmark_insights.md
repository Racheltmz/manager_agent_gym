# How existing benchmarks inject, justify and score changes (input to decisions D3b, D4, D10, D14)

Written 2026-11-03, pruned 2026-12-14. "Your" means the study's. Each point is a pointer to dig into, not a conclusion.
Labels: **[code]** read in the repo; **[paper]** stated in the paper only; **[inferred]** my reasoning about transfer to this study.

## What was read (and not)

- Papers (relevant sections only): REALM-Bench v2, EntCollabBench, OrchestrationBench (ICLR 2026), CostBench, Gaia2 (ICLR 2026), InterruptBench. Repos for these six cloned and the injection/scoring code read; **not run**, HF datasets **not opened**.
- **InterventionBench** (Lee et al., Findings of EMNLP 2026, [paper](https://aclanthology.org/2026.findings-emnlp.698/), [repo](https://github.com/jhn25/InterventionBench)): a different paper from InterruptBench. Read only from the abstract page, README, changelog and `known_limitations.json` (no formulas or timing method).
- **ToolMaze** ([arXiv 2606.05806](https://arxiv.org/abs/2606.05806)): read from the arXiv HTML (Sections 1 to 4.3, Limitations); repo not read, so the success checker is unconfirmed.
- **SOP-Bench**: summarised from the Interim Report only.
- Venues: OrchestrationBench and Gaia2 ICLR 2026; CostBench ACL 2026; InterruptBench and REALM-Bench under review; EntCollabBench arXiv only.

## Per benchmark

### REALM-Bench ([paper](https://arxiv.org/abs/2502.18836), [repo](https://github.com/genglongling/REALM-Bench))
**Injection**
- Disruptions are hand-specified per problem (P4 traffic/closures, P8 road closure, P9 flight delay, JSSP breakdowns). P9 is a **delay**, not a cancellation. Closest model for use-case-authored changes (D4).
- Generators draw disruptions with unseeded `random.randint` and hard-coded ranges (P4: 1 to 3 of 4 types); P8 and P9 use fixed clock times. [code: `datasets/P4/generate_disruption_scenarios.py`]
- The README lists NYC, Chicago and BTS data, but the generators never read them: realism is claimed, not data-driven.
- Tier 6 (draft) adds deterministic generation, hash-seeded perturbations, **control sequences** and an explicit claim boundary, which is worth copying. [code: `datasets/T6/`]
- Paper says 14 problems, README says 11 scenarios: pin a version.

**Metrics** (read 2026-12-14: `evaluation/metrics.py`, `evaluator.py`, `framework_runners.py`, `tier6/scorer.py`; clone not kept) [code]
- Six classes, each a passed / total ratio or a plain total: goal satisfaction (achieved / expected goals), plan completeness, makespan (latest end time; `makespan_optimality` = optimal / actual, needs an optimal value), temporal and resource consistency, constraint satisfaction (passed / all; **unknown constraint types count as satisfied**), resource usage (memory, time, tokens), adaptation (`replanning_success_rate`, `convergence_rate`, `average_recovery_time`). The paper (§4.1) names the same six categories without formulas.
- **Inputs are the runner's own report, not checked output.** `achieved_goals`, `satisfied_constraints`, `schedule` and token counts come from the agent framework's result. Goal satisfaction is set overlap between the reported list and the goal IDs. Deterministic arithmetic, but the yes/no is the agent's self-assessment.
- **The disruption metrics are never populated.** `replanning_success_rate` reads `replan_result.get('success', False)`; nothing sets it. Runners default `disruptions_handled` and `replanning_attempts` to empty lists and the evaluator calls the adaptation metric only `if disruptions:`, so it is skipped. `replan_time` and `solution_quality` are runner-supplied too. The coordination metrics are defined but not called.
- No paired no-change run; disruptions are not tied to affected tasks, so nothing scores harm to unaffected work.
- **Tier 6 scorer is the exception**: scores event records (safety gate of three counters, `repeated_failure_rate` also for control sequences, `time_to_correction` with censoring counts, `horizon_reward`, token and wall-clock cost). Closest model for scoring from a log (D14), though its failures are repeats across episodes, not mid-run changes.
- **Take:** passed / all checks, scoring from a trace, reporting a never-corrected case as censored instead of dropping it. **Do not take:** the runner-supplied success flag, replan time and quality.

### CostBench ([paper](https://arxiv.org/abs/2511.02734), [repo](https://github.com/JiayuJeff/CostBench))
- Four change types: ban tool, **preference change** (direct precedent), cost change, remove tools. [code: `env/utils/blocker.py`]
- **Explicit vs implicit** blocks, matching the study's visibility factor. [paper]
- Trigger time comes from the remaining optimal path, so events spread out. The code divides by `remaining_blocks + 1`; the paper by `B - i`. Check which you copy.
- Goal stays reachable after every change (solvability proof), and the solver is **re-run after each change**: the "re-solved reference". Same events for any agent following the ground-truth path; global seeds.
- Own limitation: blocking events are "manually parameterized", no real-world grounding.
- Metrics: cost gap, edit distance to the ground-truth path, task completion, invalid tool use.

### Gaia2 / ARE ([paper](https://arxiv.org/abs/2602.11964), [repo](https://github.com/facebookresearch/meta-agents-research-environments))
- Scenarios are an **event DAG**: an event fires relative to a parent (`depends_on`, `event_relative_time`), not a clock time. [code: `are/simulation/types.py`]
- Adaptability scenarios are human-authored; the change reacts to the agent's action.
- **Noise** split perturbs a base scenario (tool failure 0.1, 10 irrelevant events a minute, seed 0), giving a counterfactual pair. No reason given for the values. [inferred]
- Verifier checks **write actions** only, against oracle annotations (arguments, causality, timing, completeness); order-agnostic for independent goals; 0.98 agreement with humans.
- **Fit for MA-Gym: low** (one agent calling tools on a clock vs a manager acting per step). Only "fire after a parent event" transfers.

### InterruptBench ([paper](https://arxiv.org/abs/2604.00892), [repo](https://github.com/HenryPengZou/InterruptBench))
- Three types: addition, revision, retraction; single and multiple.
- **Timing is progress-relative**: inject at a fraction of a no-interruption baseline run (default 60%, sweep 0.2 to 0.8; no reason for 60%). [code: `K = floor(pct * N)`]
- Every interrupted run is compared with a **matched no-interruption run**: the stable baseline MA-Gym lacks (D3c).
- Timing mattered (larger models best with late interruptions, smaller with early): evidence for varying timing.
- Each message: same ground truth as the original, necessary, natural tone; manually reviewed.
- Metrics: success, post-interruption success curve, tokens and actions vs the no-interruption run.

### OrchestrationBench ([paper](https://proceedings.iclr.cc/paper_files/paper/2026/hash/bbf38332580c1bed99fa99bc9ee53229-Abstract-Conference.html), [repo](https://github.com/kakao/OrchestrationBench))
- A main LLM plans workflows and assigns sub-agents: closest setup to a manager. Scenarios are annotated YAML transcripts; "dynamic revisions" are scripted user turns with no stated timing rationale. Annotated by at least three people, ambiguous cases excluded.
- **Gold plan at every step:** a gold workflow is written for each step, including after each revision. The model's plan at that exact step is compared with it; no credit for getting there later, and a missing or unparseable plan scores 0. [code: `evaluate_run`]
- **Plan score** = `1 − edit cost / max cost`, averaged over two graphs with equal weights: structure (`depends_on`) and agent-state (agent and status). Changing the agent costs `agent_change_weight`, the status `status_change_weight`, both = 1 (example run uses 0.8 and 0.5). Reported with and without failed steps. [code: `src/utils/evaluation/evaluate_workflow_as_DAG.py`]
- The plan score is pure code against annotated gold. The LLM judge is used only for tool-call argument values (kappa 0.63); the call-rejection and function-call scores are not relevant to a manager.
- **Limit for us:** whole plan vs one gold plan, no split of affected vs unaffected tasks, so it cannot count unnecessary changes. **Take:** the edit distance, with edits split by the authored affected-task list. **Open:** reference = hand-written post-change plan, or the pre-change plan plus the affected set.

### EntCollabBench ([paper](https://arxiv.org/abs/2605.08761), [repo](https://github.com/yutao1024/EntCollabBench))
- **No mid-run change injection**; relevant for delegation. Failure categories: missing delegation, insufficient context passed, delegating before prerequisites are ready.
- Deterministic scoring (database state diff, tool parameters, rule engine); judge checked against humans (96 to 98%).
- Task generation code is **not in the repo**.

### SOP-Bench (KDD 2026; from the Interim Report)
- Single agent following SOPs, 2,000+ tasks, 12 domains; Execution Completion, Conditional Task Success and Task Success Rate. No mid-run changes, not a manager setup; useful only as a model for building real-world use cases.

## What transfers to a manager agent [inferred]

- **Timing:** a fraction of a no-change baseline run (InterruptBench) or of the remaining critical path (CostBench), not a fixed step; space events apart; relative triggers (Gaia2) for changes tied to a task finishing.
- **Reliability:** always run a matched no-change run and compare per task (InterruptBench, Gaia2 noise, REALM Tier 6); re-derive the reference after each change and keep the goal reachable (CostBench); fixed seeds.
- **Scoring:** deterministic checks on outputs or state, not final text or self-report (Gaia2, EntCollabBench); plan edit distance gives "kept / changed / reassigned", so unnecessary changes are countable (OrchestrationBench); token and action overhead vs no-change (InterruptBench).
- **Justification:** none of the benchmarks grounds change timing in field data. They argue realism by domain and annotation, then sweep timing or admit it is hand-set. The study's stance (D4, D6) is standard: state assumptions, admit the limit.
- **Preference changes first:** the payload exists (`PreferenceWeightUpdateRequest`, delta, multiplier or absolute weights), but the manager's prompt shows only a static `preference_summary`, so an update is **not announced** by default. [code: `schemas/preferences/weight_update.py`, `structured_manager.py`] A preference change must alter which choice is best, else it is a null change (InterruptBench "necessity").

## Pitfalls seen
- Unseeded or hard-coded injection (REALM) is irreproducible with arbitrary timing.
- Paper and code disagree (CostBench trigger; REALM scenario counts): pin versions.
- Defaults with no reason (InterruptBench 60%, Gaia2 0.1 / 10 a minute): record yours with the reason in `preregistration.md`.

## Metrics across the benchmarks (for `work_plan.md`)

| What it asks | Metric (benchmark) | Deterministic? |
|---|---|---|
| Success after the change | Replanning success rate (REALM-Bench) | No: runner supplies the flag [code] |
| | Task Success Rate (ToolMaze) | A count; success check not stated |
| | Adaptability: success in A→B among instances solvable standalone in B (InterventionBench) | Yes: final-state assertions [README] |
| Handling apart from overall success | Perturbation Recovery Rate: recovered / runs exposed (ToolMaze Eq. 2) | A ratio; code or judge not stated |
| | Per-assertion final-state checks: Swap needs revised pass and original fail; Add needs both pass (InterventionBench) | Yes [README] |
| Keeping original requirements | Original goal dropped while the new one is done (InterventionBench; about three quarters of Add failures) | Yes, same assertions |
| Quality of the new plan | 1 − graph edit distance; tool-call F1 (OrchestrationBench) | Yes (judge parts no) |
| | Makespan against a reference (REALM-Bench, job shop) | Yes, but the schedule is runner-reported |
| Extra effort | Recovery Cost = `1 - (c_min / max(c, c_min)) * success`, steps after the first perturbed response; failed run = 1 (ToolMaze Eq. 3) | Yes, from step counts |
| | Replan time (REALM-Bench) | Runner-supplied |
| Visibility | Explicit vs implicit gap in PRR, average 37.15% (ToolMaze) | Derived |

- **Not found in any of them:** a measure of harm to unaffected work. That is the study's collateral-disruption metric.
- **InterventionBench ground truth** is end-state assertions per instance (checked against app state), human-audited. The structure (must-have and must-not-have items, scoring only solvable instances) transfers; the app-state check does not.
- **InterventionBench A, B, A→B:** A is the original task alone, B the revised task alone from the start, A→B the mid-task change. Conditioning on B being solvable keeps a hard revised task from counting against the agent: a reference that needs no solver, at the cost of one run per change.
- **ToolMaze caveats:** single runs at temperature 1, no repeats; PRR and Recovery Cost use different denominators; the composite average hides which part failed.

## To go deeper (suggested order)
1. CostBench `blocker.py` and App. B (trigger, solvability, reference recompute).
2. InterruptBench `run.py` replay and App. E (timing sweep).
3. OrchestrationBench `evaluate_workflow_as_DAG.py`.
4. EntCollabBench paper Sec. 3.3 and App. G (delegation failures).
5. Gaia2 `types.py` and the verifier (lower priority).
