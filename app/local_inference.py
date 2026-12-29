
import asyncio
import hmac
import httpx

from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sentence_transformers import SentenceTransformer

# --------------------------------------------------
# Configuration
# --------------------------------------------------

class InferenceSettings(BaseSettings):
    INFERENCE_SERVICE_TOKEN: str

    BGE_MODEL: str = "BAAI/bge-small-en-v1.5"

    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen2.5:3b-instruct"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings = InferenceSettings()

# --------------------------------------------------
# Request schemas
# --------------------------------------------------

class EmbeddingRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=20000)

# --------------------------------------------------
# Load BGE model once during startup
# --------------------------------------------------

embedding_model = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global embedding_model

    print("Loading BGE embedding model...")

    embedding_model = await asyncio.to_thread(
        SentenceTransformer,
        settings.BGE_MODEL
    )

    print("BGE model loaded successfully!")
    print(
        "Embedding dimensions:",
        embedding_model.get_embedding_dimension()
    )

    yield

    embedding_model = None
    print("Inference service stopped.")

app = FastAPI(
    title="Study Buddy Local Inference Service",
    version="1.0.0",
    lifespan=lifespan
)

# --------------------------------------------------
# Authentication
# --------------------------------------------------

async def verify_token(
    x_study_buddy_token: str = Header(default="")
):
    if not hmac.compare_digest(
        x_study_buddy_token,
        settings.INFERENCE_SERVICE_TOKEN
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid inference service token"
        )

# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "embedding_model_loaded": embedding_model is not None
    }

# --------------------------------------------------
# Generate embeddings
# --------------------------------------------------

@app.post(
    "/embeddings",
    dependencies=[Depends(verify_token)]
)
async def generate_embedding(request: EmbeddingRequest):

    if embedding_model is None:
        raise HTTPException(
            status_code=503,
            detail="Embedding model is not ready"
        )

    embedding = await asyncio.to_thread(
        embedding_model.encode,
        request.text,
        normalize_embeddings=True
    )

    return {
        "embedding": embedding.tolist(),
        "dimensions": len(embedding)
    }

# --------------------------------------------------
# Generate LLM response through Ollama
# --------------------------------------------------

@app.post(
    "/chat",
    dependencies=[Depends(verify_token)]
)
async def chat(request: ChatRequest):

    url = f"{settings.OLLAMA_BASE_URL}/api/chat"

    payload = {
        "model": settings.OLLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": request.question
            }
        ],
        "stream": False
    }

    try:
        async with httpx.AsyncClient(timeout=180.0) as client:
            response = await client.post(
                url,
                json=payload
            )

            response.raise_for_status()

            data = response.json()

        return {
            "answer": data["message"]["content"]
        }

    except httpx.HTTPError as error:
        raise HTTPException(
            status_code=502,
            detail="Could not communicate with the local Ollama service"
        ) from error