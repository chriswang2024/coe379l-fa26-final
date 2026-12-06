import os
from openai import OpenAI


BASE_URL = os.environ["LLM_BASE_URL"]
API_KEY = os.environ["LLM_API_KEY"]
MODEL = os.environ["LLM_MODEL"]

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)


# generate a response using the configured llm
def generate_text(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.0,
    max_tokens: int = 300
) -> str:

    completion = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens
    )

    content = completion.choices[0].message.content

    if content is None:
        raise RuntimeError(
            "The inference service returned no message content."
        )

    return content