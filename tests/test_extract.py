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


from copilot.llm.client import FakeLLMClient, ScriptedLLMClient  # update this import


def test_extract_retries_after_bad_json():
    client = ScriptedLLMClient(["not json at all", VALID_RESPONSE])

    result = extract_change_request("any email", client)

    assert result.part_number == "FS-200"
    assert client.calls == 2  # failed once, succeeded on the 2nd try


def test_extract_gives_up_after_max_attempts():
    client = ScriptedLLMClient(["bad", "bad", "bad"])

    with pytest.raises(ValidationError):
        extract_change_request("any email", client)

    assert client.calls == 3  # tried exactly MAX_ATTEMPTS times
