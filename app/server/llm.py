import os
import time

from openai import OpenAI


BASE_URL = os.environ["LLM_BASE_URL"]
API_KEY = os.environ["LLM_API_KEY"]
MODEL = os.environ["LLM_MODEL"]

REQUEST_INTERVAL = float(
    os.getenv("LLM_REQUEST_INTERVAL", "0")
)

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    max_retries=0
)

last_request = 0.0


# generate a response using configured llm
def generate_text(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.0,
    max_tokens: int = 300
) -> str:

    global last_request

    # enforce minimum time between model requests
    elapsed = time.monotonic() - last_request

    if elapsed < REQUEST_INTERVAL:
        time.sleep(REQUEST_INTERVAL - elapsed)

    last_request = time.monotonic()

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