from app.config.settings import get_settings

from google import genai
from google.genai import types


async def generate_response(
    prompt: str,
    system_prompt: str = (
        "You are a helpful AI assistant. "
        "Answer accurately and clearly."
    ),
    history: list[dict] | None = None,
    max_tokens: int | None = None,
    timeout_seconds: int = 600,
) -> str:

    settings = get_settings()

    # Convert conversation history into Gemini's format
    contents = []

    if history:
        for item in history:
            if item["role"] in ("user", "assistant"):
                role = "user" if item["role"] == "user" else "assistant"

                contents.append(
                    types.Content(
                        role=role,
                        parts=[
                            types.Part.from_text(text=item["content"])
                        ],
                    )
                )


    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=prompt)],
        )
    )

    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        max_output_tokens=max_tokens,
    )

    client = genai.Client(
        api_key=settings.llm_api_key.get_secret_value(),
        http_options=types.HttpOptions(
            timeout=timeout_seconds * 1000
        ),
    )

    try:
        async with client.aio as async_client:
            response = await async_client.models.generate_content(
                model=settings.llm_model,
                contents=contents,
                config=config,
            )

        return response.text or ""

    finally:
        await client.aio.aclose()