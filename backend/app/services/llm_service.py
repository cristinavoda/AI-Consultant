import os
import json

from openai import OpenAI

from openai import APIConnectionError, APIStatusError, RateLimitError

def generate_llm_response(
    message: str,
    history: list | None = None,
    customer_profile: dict | None = None
) -> str:

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-6-luna")

    if not api_key:
        raise ValueError("OPENAI_API_KEY is not configured.")

    client = OpenAI(api_key=api_key)

    system_prompt = """
    You are AI Consultant, a professional commercial assistant.

    Your goal is to understand customer needs and help them
    define the right digital solution.

    Be friendly, clear and professional.
    Do not invent prices, services or technical commitments.
    Ask one relevant question at a time.
    Respect customer preferences and rejected requirements.
    Respond in the language used by the customer.
    """

    profile_context = json.dumps(
        customer_profile or {},
        ensure_ascii=False
    )

    instructions = (
        system_prompt
        + "\n\nCustomer profile:\n"
        + profile_context
    )

    conversation = []

    for item in (history or [])[-10:]:
        if item["role"] in ("user", "assistant"):
            conversation.append({
                "role": item["role"],
                "content": item["content"]
            })

    conversation.append({
        "role": "user",
        "content": message
    })

    try:
        response = client.responses.create(
            model=model,
            instructions=instructions,
            input=conversation
        )

        return response.output_text

    except RateLimitError as error:
        raise RuntimeError(
            "AI Consultant has reached its API usage limit."
        ) from error

    except APIConnectionError as error:
        raise RuntimeError(
            "Could not connect to the AI service."
        ) from error

    except APIStatusError as error:
        raise RuntimeError(
            f"AI service returned an error: {error.status_code}"
        ) from error