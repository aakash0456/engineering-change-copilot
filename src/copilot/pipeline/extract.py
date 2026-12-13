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
    from pathlib import Path

    from copilot.llm.client import GroqClient

    email = Path("data/synthetic/emails/email_001.txt").read_text()
    result = extract_change_request(email, GroqClient())
    print(result.model_dump_json(indent=2))