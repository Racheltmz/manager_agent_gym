"""
LLM Action Utilities for Manager Agents.

Simple utility functions for building LLM constraints and action descriptions
without the overhead of a registry class.
"""

from typing import Type, Union
from pydantic import BaseModel, ConfigDict, Field

from ...schemas.execution.manager_actions import BaseManagerAction
from ...schemas.execution.manager_actions import (
    AssignTaskAction,
    CreateTaskAction,
    RemoveTaskAction,
    RefineTaskAction,
    AddTaskDependencyAction,
    RemoveTaskDependencyAction,
    InspectTaskAction,
    DecomposeTaskAction,
    SendMessageAction,
    NoOpAction,
    GetWorkflowStatusAction,
    GetAvailableAgentsAction,
    GetPendingTasksAction,
)


def build_action_constraint_schema(
    action_classes: list[type[BaseManagerAction]],
) -> Type[BaseModel]:
    """
    Build Pydantic constraint schema for LLM structured output.

    Args:
        action_classes: List of action classes that inherit from BaseManagerAction

    Returns:
        Pydantic model that constrains LLM to valid actions
    """
    # Build Union type explicitly using typing.Union
    action_union = (
        Union[tuple(action_classes)] if len(action_classes) > 1 else action_classes[0]
    )

    class ConstrainedManagerAction(BaseModel):
        reasoning: str = Field(
            description="Your reasoning for choosing this action to advance the workflow"
        )
        action: action_union = Field(description="The specific action to take")  # type: ignore[valid-type]

    return ConstrainedManagerAction


# Note: parse_action_response has been removed. Structured generation now
# returns validated action instances directly from the LLM client.


def get_action_descriptions(
    action_classes: list[type[BaseManagerAction]],
) -> dict[str, str]:
    """
    Extract descriptions from action class docstrings and field information.

    Args:
        action_classes: List of action classes

    Returns:
        Dictionary mapping action types to descriptions including arguments
    """
    descriptions = {}
    for action_class in action_classes:
        # Get action type from the class using model_fields
        try:
            field_info = action_class.model_fields["action_type"]
            action_type = field_info.default

            if action_type is not None:
                # Extract description from the class docstring
                docstring = action_class.__doc__
                base_description = ""
                if docstring:
                    # Take the first line of the docstring, stripped of whitespace
                    base_description = docstring.strip().split("\n")[0]
                else:
                    # Fallback if no docstring is found
                    base_description = f"Action type: {action_type}"

                # Extract field information (excluding action_type and inherited fields)
                field_descriptions = []
                for field_name, field_info in action_class.model_fields.items():
                    # Skip action_type and fields inherited from BaseManagerAction
                    if field_name in [
                        "action_type",
                        "success",
                        "result_summary",
                        "reasoning",
                    ]:
                        continue

                    # Get field type annotation
                    field_type = "unknown"
                    try:
                        if field_info.annotation:
                            field_type = str(field_info.annotation)
                            # Clean up type annotation for readability
                            field_type = (
                                field_type.replace("typing.", "")
                                .replace("<class '", "")
                                .replace("'>", "")
                            )
                    except AttributeError:
                        field_type = "unknown"

                    # Get field description from Field() if available
                    field_desc = ""
                    try:
                        if field_info.description:
                            field_desc = field_info.description
                    except AttributeError:
                        field_desc = ""

                    # Get default value if available
                    default_info = ""
                    try:
                        if field_info.default is not None and field_info.default != ...:
                            # ... is Ellipsis, means required field
                            default_info = f" (default: {field_info.default})"
                    except AttributeError:
                        default_info = ""

                    # Format the field description
                    field_line = f"  - {field_name}: {field_type}"
                    if field_desc:
                        field_line += f" - {field_desc}"
                    if default_info:
                        field_line += default_info

                    field_descriptions.append(field_line)

                # Combine base description with field descriptions
                full_description = base_description
                if field_descriptions:
                    full_description += "\n  Arguments:"
                    full_description += "\n" + "\n".join(field_descriptions)

                descriptions[action_type] = full_description

        except (AttributeError, KeyError):
            # Skip classes that don't have proper action_type field
            continue

    return descriptions


def get_default_action_classes() -> list[type[BaseManagerAction]]:
    """
    Get the default set of action classes.

    Returns:
        List of default action classes including hierarchical task decomposition capabilities
    """

    return [
        # Task assignment and basic workflow actions
        AssignTaskAction,
        CreateTaskAction,
        RemoveTaskAction,
        # Hierarchical task decomposition and editing
        RefineTaskAction,
        AddTaskDependencyAction,
        RemoveTaskDependencyAction,
        DecomposeTaskAction,
        # Observability-increasing actions
        InspectTaskAction,
        GetWorkflowStatusAction,
        GetAvailableAgentsAction,
        GetPendingTasksAction,
        # Communication and control
        SendMessageAction,
        # RequestEndWorkflowAction,
        NoOpAction,
    ]


# Action descriptions for teams with AI workers only. The default descriptions send approvals
# to human agents. These subclasses change the text the model reads and nothing else.
class _AIOnlyAssignTaskAction(AssignTaskAction):
    """Assign a ready task to an available, appropriate agent.

    Use when:
    - A validated task is READY and a matching agent has capacity

    Examples:
    - Assign "Draft technical memo" to `ai_analyst_1` (READY and cheap to parallelize)
    - Assign "Generate regulatory filing draft" to `ai_writer` after requirements clarified

    All workers are AI agents. Give approval, review and sign-off tasks to the agent whose role fits.
    """

    model_config = ConfigDict(title="AssignTaskAction")


class _AIOnlyCreateTaskAction(CreateTaskAction):
    """Create a new actionable task to advance the workflow.

    Use when:
    - Agents are idle and no READY tasks exist (pipeline gap)
    - You need explicit artifacts to satisfy constraints or evaluators
    - You want to introduce approvals/reviews as tasks

    Examples:
    - Create "Stakeholder approval: v1 solution proposal"
    - Create "Compliance review: data lineage evidence" to satisfy a hard constraint
    - Create "Risk register update" to document tradeoffs and decisions
    """

    model_config = ConfigDict(title="CreateTaskAction")


class _AIOnlyDecomposeTaskAction(DecomposeTaskAction):
    """Break a complex task into smaller subtasks via AI.

    Will return a summary of the decomposition and the subtasks created for the task

    Use when:
    - A task is too broad or ambiguous
    - Parallelization would increase throughput
    - Sequencing benefits from explicit dependencies

    Examples:
    - Split "Regulatory filing" into "Collect artifacts" -> "Draft sections" -> "Approval"
    - Split "Model training" into data prep, training, evaluation, and packaging
    """

    model_config = ConfigDict(title="DecomposeTaskAction")


def get_ai_only_action_classes() -> list[type[BaseManagerAction]]:
    """The default action classes, without the instructions that route work to humans.

    Opt in with ``ChainOfThoughtManagerAgent(..., action_classes=get_ai_only_action_classes())``.
    """
    replacements: dict[type[BaseManagerAction], type[BaseManagerAction]] = {
        AssignTaskAction: _AIOnlyAssignTaskAction,
        CreateTaskAction: _AIOnlyCreateTaskAction,
        DecomposeTaskAction: _AIOnlyDecomposeTaskAction,
    }
    return [replacements.get(c, c) for c in get_default_action_classes()]
