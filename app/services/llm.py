import httpx

from app.config import settings


async def ask_llm(question: str) -> str:

    url = f"{settings.OLLAMA_BASE_URL}/api/chat"

    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ],
        "stream": False
    }

    async with httpx.AsyncClient(timeout=120.0) as client:

        response = await client.post(
            url,
            json=payload
        )

        response.raise_for_status()

        data = response.json()

        return data["message"]["content"]