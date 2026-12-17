# Main commands for developer

> Direction: a benchmark and empirical study of manager agents under mid-workflow change, built on MA-Gym (`CLAUDE.md`, `agent_context/problem.md`). **No study command exists yet**: the change layer, the scorer and the study runner are not built. Only the generic MA-Gym commands below exist. Run from the repo root with `uv run`.

## Free (no LLM call)

```
uv run pytest tests -q --deselect tests/test_llm_interface.py::test_live_openai_models_return_pydantic
                                        # whole suite (the live test calls the OpenAI API when OPENAI_API_KEY is set)
uv run pytest tests/test_assign_restart.py tests/test_cot_team_awareness.py tests/test_skip_llm_judge.py -q   # fixes the study relies on (ML-052, ML-053, no-judge)
bash scripts/eval.sh                    # analyse existing runs only (reads files)
bash scripts/launch_dashboard.sh        # dashboard on :5173 (read-only; never starts a run)
```

## Costs money (only when the user's current message asks for it)

```
bash scripts/run.sh                     # one MA-Gym example workflow, one manager mode, then analysis (OpenAI API)
```

`examples/run_examples.py --variant <label>` writes a variant run to `<output_dir>/<workflow>__<label>/` instead of the baseline's folder (no `--variant` leaves paths unchanged). `scripts/run.sh` does not pass it yet.
`scripts/run.sh` targets MA-Gym's example workflows (`WORKFLOWS`, `MODE`); it will need adapting to the study's scenarios. Do not run it to test edits: check with `bash -n`, or `STAGE=eval`.

## Planned for the study (not built)

A no-change run, one run per change type (task, goal, preference), the frozen CoT baseline run, the reference conditions (ignore, replan from scratch), the improvement runs, the analysis script and a no-spend cost estimator (build the real prompts and count tokens without calling a model). Add each command here when it exists.

## Left over from earlier directions (not deleted, not needed)

The MA-Gym example workflows, `examples/scenarios.py`, `examples/cli.py` and `AgentRegistry.schedule_agent_add/remove` are original MA-Gym and stay.

| Item | Why it is not needed | Suggested action |
|---|---|---|
| Dashboard join/leave pieces: "Non-stationarity handling" and join-timeline sections and the "mid-episode joiners" filter in `MetricsPage.tsx`; `/api/joins` and `/api/nonstationarity` in `dashboard/server/main.py`; `list_joins`, `nonstationarity_by_mode` in `dashboard/server/data.py`; the "team" view and the `specialist_loss` scenario root in `dashboard/server/compare.py` and `dag.py` | Views over join/leave results | Remove together with a rework of `dashboard/analysis/analyze_runs.py` |
| `dashboard/analysis/analyze_runs.py` | Its summaries are built from each agent's join event; its docstring still points to the removed `scripts/run_all.sh` | Rewrite for change-specific measures (`agent_context/work_plan.md`) |
| `dashboard/outputs/cot/legal_m_and_a_team*` (about 146 MB) and `simulation_outputs/` | Outputs of earlier join/leave runs; git-ignored, so **not recoverable** once deleted | Your call: archive or delete |
| `docs/` (MA-Gym docs site, `_tmp_graphviz/`), `mkdocs.yml`, root `LIBRARY_DOCUMENTATION.md`, `QUICK_START_GUIDE.md`, `TECHNICAL_ARCHITECTURE.md` | Original MA-Gym documentation | Leave |
