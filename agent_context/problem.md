# Problem statement

Source: [`Interim Report.pdf`](Interim%20Report.pdf) ("A Benchmark and Empirical Study of Manager Agents under Mid-Workflow Change"). That report is the source of truth; if this file disagrees with it, the report wins.
Anything not stated in the report is marked **(carried over)**: kept from earlier notes and still to be confirmed.

## Problem

MA-Gym (Masters et al., 2025) names four challenges for autonomous manager agents: hierarchical decomposition, **non-stationary multi-objective optimisation**, ad hoc team coordination, and governance by design. This project studies the second and **extends the paper's definition**: the Manager Agent paper frames it as multi-objective optimisation with non-stationary **preferences** (the stakeholder re-ranks objectives mid-execution); here the non-stationarity also covers **tasks and goals**. The question is how a manager agent keeps a workflow coordinated while **tasks, goals and preferences change** during execution.

## Findings that motivate the project

1. No benchmark evaluates a manager agent across task, goal and preference changes. Existing benchmarks test one change at a time, or single-agent settings.
2. MA-Gym is the closest base, but for studying changes it has three limitations:
   - (a) **Coverage:** it includes team and preference changes, not task or goal changes.
   - (b) **Justification:** nothing says why a change occurs at the point it does, so the injected changes are not realistic or intentional enough to be reliable.
   - (c) **Metrics:** scores are reported for the whole workflow and do not isolate how well the manager responds to a change.

## What the project does

1. **Benchmark.** Extend MA-Gym so each injected change has a clear reason, a timing and a set of affected tasks, across the three change types (task, goal, preference). "Reliable" means: the events in the workflow are justifiable and reflect real-world operations, and managers are easy to plug in. Guided by the Agentic Benchmark Checklist (ABC; Zhu et al., 2025), see [`ABC.md`](ABC.md).
2. **Metrics.** Measures of how well the manager handles a change, separate from overall workflow quality.
3. **Empirical study.** Run a baseline manager, analyse its failures per change type, and improve it iteratively, judged on task completion, constraint adherence and execution efficiency.

## Research questions (derived from the report; confirm)

1. How does the baseline manager behave under task, goal and preference changes, and what are its main failure modes?
2. Which training-free changes to the manager improve task completion, constraint adherence and execution efficiency, and for which change type?
3. What does each improvement cost in model calls and tokens?

## Setting (carried over)

- Benchmark base: MA-Gym's existing workflows (`examples/end_to_end_examples/`), improved, not replaced. Elements may be borrowed from peer-reviewed benchmarks (REALM-Bench is the one named so far). Workers are AI agents only: MA-Gym's mock human workers are turned into AI agents with the same roles (decisions D18).
- Baseline manager: MA-Gym's CoT manager. The report says only "a baseline manager"; the CoT choice is carried over.
- Compared against reference conditions (ignore the change, replan from scratch), not against other published methods.

## Out of scope (carried over)

Team changes (agents joining, leaving or becoming unavailable), environmental disruptions (the report does not list them), error recovery, comparison with other published methods.

## Limitations to state in the write-up

- Workers are AI agents only, so findings are not claimed for teams that include humans.
- Workers produce written outputs only; real actions (for example revoking access or sending a notice) are not performed, and some of MA-Gym's built-in worker tools (information search, analysis, metrics) return placeholder results. Workers also have a real web search tool that sends query text to outside services when its keys are set.
- Worker capacity is not enforced: one worker can run any number of ready tasks at once.
- The breach workflow has no step for notifying law enforcement.
- The judge is shown task descriptions next to outputs, so it may credit what a task asks for rather than what was done.
- A worker is given only its own task's name and description, not the goal or other tasks' outputs, so workers may describe the incident differently. A change reaches a worker only through an edited task or a message.
- MA-Gym's judge instructions allow part marks, so judged scores can fall between a rubric's fixed steps.
- MA-Gym's displayed budget and expected hours count parent and subtask estimates twice; no score in the breach workflow uses them.
- Only the hard constraints are checked in the constraint score; notification deadlines, counsel approval and privilege labelling are not checked there, and two of its code checks always pass for the breach workflow.
- Leaked secrets are detected by matching strings such as "password:"; a legitimate password-reset notice written that way fails the rule, and other formats are missed.
- One benchmark base and cheap model tiers; findings may not transfer to other workflows.
- Changes are authored for chosen use cases, with a stated reason, not measured from real workflows. Results hold for the anchors chosen; they are not claimed to match how often or when changes occur in practice.
- Where no exact solver exists the reference for outcome quality is weaker.
- MA-Gym's metrics were not designed to measure change handling (limitation c), so their validity here is argued directly.
- The LLM judge sees only the first 300 characters of each output, so judged scores can miss evidence or leaks further down.
- A hard constraint counts as met when a task it names is completed; what the task produced is not checked by code. The judge's view of it is recorded but not scored (D19).

## Retired directions (one line)

Open ad hoc teamwork (workers joining and leaving) and adaptive replanning under agent loss were dropped; see git history (commits up to c346d57).
