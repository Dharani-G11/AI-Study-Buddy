
import httpx

from app.config import settings


async def ask_llm(question: str) -> str:
    """
    Send a question to the local inference service,
    which forwards it to the Ollama Qwen model.
    """

    url = (
        f"{settings.INFERENCE_SERVICE_URL.rstrip('/')}"
        "/chat"
    )

    headers = {
        "X-Study-Buddy-Token": settings.INFERENCE_SERVICE_TOKEN
    }

    payload = {
        "question": question
    }

    try:
        async with httpx.AsyncClient(timeout=180.0) as client:
            response = await client.post(
                url,
                json=payload,
                headers=headers
            )

            response.raise_for_status()

            data = response.json()

        return data["answer"]

    except httpx.HTTPError as error:
        raise RuntimeError(
            "Failed to get a response from the local Qwen inference service."
        ) from error
