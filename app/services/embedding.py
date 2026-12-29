
import httpx

from app.config import settings


def generate_embedding(text: str) -> list[float]:
    """
    Generate a 384-dimensional embedding using the
    local BGE inference service.
    """

    url = (
        f"{settings.INFERENCE_SERVICE_URL.rstrip('/')}"
        "/embeddings"
    )

    headers = {
        "X-Study-Buddy-Token": settings.INFERENCE_SERVICE_TOKEN
    }

    payload = {
        "text": text
    }

    try:
        with httpx.Client(timeout=120.0) as client:
            response = client.post(
                url,
                json=payload,
                headers=headers
            )

            response.raise_for_status()

            data = response.json()

        embedding = data["embedding"]
        dimensions = data["dimensions"]

        if dimensions != 384 or len(embedding) != 384:
            raise ValueError(
                f"Expected 384 dimensions, received {dimensions}"
            )

        return embedding

    except httpx.HTTPError as error:
        raise RuntimeError(
            "Failed to generate embedding using the local inference service."
        ) from error
