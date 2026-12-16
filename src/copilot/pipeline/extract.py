from copilot.pipeline.prompts import EXTRACTION_SYSTEM_PROMPT
from copilot.pipeline.schemas import ChangeRequest
from pydantic import ValidationError

MAX_ATTEMPTS = 3


def extract_change_request(email_text: str, client) -> ChangeRequest:
    """Extract a structured change request from a customer email using an LLM client."""
    last_error = None
    for attempt in range(MAX_ATTEMPTS):
        raw = client.complete(
            EXTRACTION_SYSTEM_PROMPT, email_text
        )  # blank 1 and 2: which prompt, which message?
        try:
            return ChangeRequest.model_validate_json(
                raw
            )  # ✅         # blank 3: the Pydantic method from my last message

        except ValidationError as error:
            last_error = error

    raise last_error


if __name__ == "__main__":
    from pathlib import Path

    from copilot.llm.client import GroqClient

    client = GroqClient()
    for path in sorted(Path("data/synthetic/emails").glob("*.txt")):
        print(f"\n===== {path.name} =====")
        result = extract_change_request(path.read_text(), client)
        print(result.model_dump_json(indent=2))