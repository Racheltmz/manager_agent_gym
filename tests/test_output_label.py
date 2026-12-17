"""Variant runs get their own output folder, so they cannot overwrite the baseline's."""

import pytest

from examples.run_examples import output_label
from manager_agent_gym.config import settings


def _run_dir(label, base):
    cfg = settings.build_labeled_output_config(
        label=label, base_output_dir=str(base), run_suffix="seed_42", label_as_subdir=True
    )
    return cfg.base_output_dir / cfg.run_id


def test_no_variant_keeps_the_plain_workflow_name():
    # Inert by default: existing runs land exactly where they did before.
    assert output_label("marketing_campaign") == "marketing_campaign"
    assert output_label("marketing_campaign", None) == "marketing_campaign"


def test_a_variant_gets_a_distinct_label():
    label = output_label("marketing_campaign", "preferences")
    assert label == "marketing_campaign__preferences"
    assert label != output_label("marketing_campaign")


def test_variant_and_baseline_runs_do_not_share_a_folder(tmp_path):
    base = _run_dir(output_label("marketing_campaign"), tmp_path)
    variant = _run_dir(output_label("marketing_campaign", "preferences"), tmp_path)
    assert base == tmp_path / "marketing_campaign" / "seed_42"
    assert variant == tmp_path / "marketing_campaign__preferences" / "seed_42"
    assert base != variant


def test_two_variants_do_not_share_a_folder(tmp_path):
    a = _run_dir(output_label("marketing_campaign", "preferences"), tmp_path)
    b = _run_dir(output_label("marketing_campaign", "task"), tmp_path)
    assert a != b


@pytest.mark.parametrize("bad", ["", "a/b", "../x", "a b", "..", "-x", "x\\y"])
def test_invalid_variant_labels_are_rejected(bad):
    with pytest.raises(ValueError):
        output_label("marketing_campaign", bad)
