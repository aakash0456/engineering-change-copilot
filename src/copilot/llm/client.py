import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def build_messages(system_prompt: str, user_message: str) -> list[dict[str, str]]:
    """Build the message list for a chat LLM call."""
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]


class GroqClient:
    def __init__(self, model: str = "openai/gpt-oss-120b"):
        self.client = Groq(
            api_key=os.getenv("GROQ_API_KEY")
        )  # blank 1: read GROQ_API_KEY from the environment
        self.model = model  # blank 2

    def complete(self, system_prompt: str, user_message: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,  # blank 3
            messages=build_messages(
                system_prompt, user_message
            ),  # blank 4: use build_messages
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content


class FakeLLMClient:
    def __init__(self, response: str):
        self.response = response
        self.calls = 0

    def complete(self, system_prompt: str, user_message: str) -> str:
        self.calls += 1
        return self.response


class ScriptedLLMClient:
    """Returns a list of responses in order, one per call. Used to test retries."""

    def __init__(self, responses: list[str]):
        self.responses = responses  # the script card
        self.calls = 0

    def complete(self, system_prompt: str, user_message: str) -> str:
        response = self.responses[self.calls]  # pick the line for this call
        self.calls += 1  # one more call done
        return response


if __name__ == "__main__":
    client = GroqClient()
    print(
        client.complete(
            'Reply in JSON with one key "answer".',
            "What is 2 + 2?",
        )
    )
