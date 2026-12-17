"""get_ai_only_action_classes: no routing of work to humans; the default classes are unchanged."""

import json

from manager_agent_gym.core.manager_agent.action_constraints import (
    build_context_constrained_action_schema,
)
from manager_agent_gym.core.manager_agent.llm_action_utils import (
    get_action_descriptions,
    get_ai_only_action_classes,
    get_default_action_classes,
)
from manager_agent_gym.schemas.execution.manager_actions import AssignTaskAction


def schema_text(classes):
    schema = build_context_constrained_action_schema(classes, None)
    return json.dumps(schema.model_json_schema())


def test_default_schema_still_routes_approvals_to_humans():
    assert "must go to a human agent" in schema_text(get_default_action_classes())


def test_ai_only_schema_never_mentions_humans():
    text = schema_text(get_ai_only_action_classes()).lower().replace("human-readable", "")
    assert "human" not in text


def test_ai_only_actions_behave_like_the_defaults():
    default, ai_only = get_default_action_classes(), get_ai_only_action_classes()
    assert get_action_descriptions(ai_only) == get_action_descriptions(default)
    assert all(issubclass(a, d) for a, d in zip(ai_only, default, strict=True))
    assert issubclass(ai_only[0], AssignTaskAction) and ai_only[0] is not AssignTaskAction
