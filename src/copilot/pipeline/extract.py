from copilot.pipeline.prompts import EXTRACTION_SYSTEM_PROMPT
from copilot.pipeline.schemas import ChangeRequest


def extract_change_request(email_text: str, client) -> ChangeRequest:
    """Extract a structured change request from a customer email using an LLM client."""
    raw = client.complete(
        EXTRACTION_SYSTEM_PROMPT, email_text
    )  # blank 1 and 2: which prompt, which message?
    return ChangeRequest.model_validate_json(
        raw
    )  # ✅         # blank 3: the Pydantic method from my last message


if __name__ == "__main__":
    from copilot.llm.client import FakeLLMClient

    fake = FakeLLMClient(
        '{"customer": "Acme", "part_number": "FS-200", '
        '"changes": [{"field": "length", "from_value": "12 in", "to_value": "14 in"}], '
        '"missing_info": ["revision"], '
        '"questions_for_customer": ["Which revision of FS-200 do you mean?"]}'
    )
    result = extract_change_request("any email text", fake)
    print(result)
    print(result.changes[0].to_value)
