import pytest
from pydantic import ValidationError
from copilot.pipeline.schemas import ChangeRequest


def test_valid_request():
    req = ChangeRequest(
        part_number="FS-200",
        changes=[{"field": "length", "to_value": "+50 mm"}],
    )
    assert req.part_number == "FS-200"
    assert req.missing_info == []  # the default worked


def test_missing_changes_fails():
    with pytest.raises(ValidationError):  # which error does Pydantic raise?
        ChangeRequest(part_number="FS-200")  # note: NO changes!
