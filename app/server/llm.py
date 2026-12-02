import os

from openai import OpenAI


# read inference service configuration from environment variables
BASE_URL = os.environ["TACC_LLM_BASE_URL"]
TAPIS_JWT = os.environ["TAPIS_JWT"]
MODEL = os.environ["TACC_LLM_MODEL"]


# initialize the openai-compatible client
client = OpenAI(
    base_url=BASE_URL,
    api_key=TAPIS_JWT
)


# send messages to the model and return generated text
def generate_text(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.0,
    max_tokens: int = 300
) -> str:

    # send the chat completion request
    completion = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens
    )

    # extract the generated message content
    content = completion.choices[0].message.content

    # reject responses without generated content
    if content is None:
        raise RuntimeError("The inference service returned no message content.")

    return content