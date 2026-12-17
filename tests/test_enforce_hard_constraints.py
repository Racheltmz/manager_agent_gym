"""enforce_hard_constraints: hard rules are checked by code and a broken one zeroes the score."""

import asyncio

from manager_agent_gym.core.evaluation.constraint_evaluator import build_constraint_evaluator
from manager_agent_gym.core.evaluation import validation_engine, validation_rules
from manager_agent_gym.core.evaluation.validation_engine import ValidationEngine
from manager_agent_gym.schemas.common.llm_responses import LLMScoredResponse
from manager_agent_gym.schemas.preferences.constraints import Constraint
from manager_agent_gym.schemas.preferences.evaluator import Evaluator
from manager_agent_gym.schemas.preferences.rubric import RunCondition, WorkflowRubric
from tests.helpers.stubs import make_empty_workflow


def broken(workflow):
    raise RuntimeError("judge unavailable")


def run(gate, **kwargs):
    evaluator = Evaluator(
        name="ev",
        rubrics=[
            WorkflowRubric(
                name="hard_constraints_enforced",
                max_score=1.0,
                evaluator_function=gate,
            ),
            WorkflowRubric(
                name="other", max_score=9.0, evaluator_function=lambda wf: 9.0
            ),
        ],
    )
    result = asyncio.run(
        ValidationEngine(seed=0, **kwargs).evaluate_timestep(
            workflow=make_empty_workflow(),
            timestep=0,
            cadence=RunCondition.EACH_TIMESTEP,
            communications=None,
            manager_actions=None,
            workflow_evaluators=[evaluator],
        )
    )
    return result.evaluation_results[0].aggregated_score


def test_off_by_default():
    assert run(lambda wf: 0.0) == 0.9


def test_violation_zeroes_the_score():
    assert run(lambda wf: 0.0, enforce_hard_constraints=True) == 0.0


def test_satisfied_constraints_keep_the_score():
    assert run(lambda wf: 1.0, enforce_hard_constraints=True) == 1.0


def test_errored_rubric_is_not_a_violation():
    assert run(broken, enforce_hard_constraints=True) == 0.9


def judge_rubric_result(skip_llm_judge=True, **kwargs):
    """Run the real constraint evaluator's hard-constraint rubric on an empty hard constraint."""
    workflow = make_empty_workflow()
    workflow.constraints.append(
        Constraint(
            name="hold",
            description="A legal hold is issued.",
            constraint_type="hard",
            enforcement_level=1.0,
            applicable_task_types=["Legal Hold"],
        )
    )
    real = build_constraint_evaluator()
    evaluator = real.model_copy(
        update={"rubrics": [r for r in real.rubrics if r.name == "hard_constraints_enforced"]}
    )
    result = asyncio.run(
        ValidationEngine(
            seed=0, skip_llm_judge=skip_llm_judge, **kwargs
        ).evaluate_timestep(
            workflow=workflow,
            timestep=0,
            cadence=RunCondition.ON_COMPLETION,
            communications=[],
            manager_actions=[],
            workflow_evaluators=[evaluator],
        )
    )
    return result.evaluation_results[0]


def fake_judge(monkeypatch, score):
    prompts = []

    async def respond(**kwargs):
        prompts.append(kwargs["user_prompt"])
        return LLMScoredResponse(reasoning="fake", score=score)

    monkeypatch.setattr(validation_rules, "generate_structured_response", respond)
    return prompts


def test_hard_constraints_are_checked_by_code():
    group = judge_rubric_result(enforce_hard_constraints=True)
    (rubric,) = group.rubric_scores
    assert rubric.error is None
    assert rubric.message == "missing/unfinished tasks for: hold"
    assert group.aggregated_score == 0.0
    assert group.aggregation_strategy == "zeroed_by_hard_constraint"


def test_judge_is_shown_the_constraints_and_does_not_change_the_score(monkeypatch):
    prompts = fake_judge(monkeypatch, score=1.0)
    group = judge_rubric_result(skip_llm_judge=False, enforce_hard_constraints=True)
    scores = {r.name: r.score for r in group.rubric_scores}
    assert scores == {"hard_constraints_enforced": 0.0, "hard_constraints_judge": 1.0}
    assert group.aggregated_score == 0.0
    assert "- hold: A legal hold is issued." in prompts[0]
    assert "A completed task is not enough" in prompts[0]


def test_judge_rubric_is_untouched_when_off(monkeypatch):
    prompts = fake_judge(monkeypatch, score=1.0)
    group = judge_rubric_result(skip_llm_judge=False)
    assert [r.name for r in group.rubric_scores] == ["hard_constraints_enforced"]
    assert group.aggregated_score == 1.0
    assert "A legal hold is issued." not in prompts[0]


def test_a_failing_judge_does_not_lower_a_passing_score(monkeypatch):
    fake_judge(monkeypatch, score=0.0)
    monkeypatch.setattr(
        validation_engine, "hard_constraints_enforced", lambda workflow, context: (1.0, "ok")
    )
    group = judge_rubric_result(skip_llm_judge=False, enforce_hard_constraints=True)
    assert group.aggregated_score == 1.0
