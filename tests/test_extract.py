import pytest
from pydantic import ValidationError

from copilot.llm.client import FakeLLMClient
from copilot.pipeline.extract import extract_change_request

VALID_RESPONSE = (
    '{"customer": "Acme", "part_number": "FS-200", '
    '"changes": [{"field": "length", "from_value": "12 in", "to_value": "14 in"}], '
    '"missing_info": ["revision"], '
    '"questions_for_customer": ["Which revision of FS-200 do you mean?"]}'
)


def test_extract_valid_response():
    fake = FakeLLMClient(VALID_RESPONSE)

    result = extract_change_request("any email", fake)

    assert result.part_number == "FS-200"
    assert result.changes[0].to_value == "14 in"
    assert result.missing_info == ["revision"]
    assert fake.calls == 1


def test_extract_missing_changes_raises():
    fake = FakeLLMClient('{"customer": "Acme", "part_number": "FS-200"}')

    with pytest.raises(ValidationError):
        extract_change_request("any email", fake)


def test_extract_broken_json_raises():
    fake = FakeLLMClient('{"part_number": "FS-200", "changes": ')

    with pytest.raises(ValidationError):
        extract_change_request("any email", fake)
