from fastapi import FastAPI
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from openai import AsyncOpenAI
import json
from pathlib import Path

app = FastAPI()

# Mount static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


class InferenceRequest(BaseModel):
    user_input: str
    reasoning_effort: str = "medium"
    openai_api_key: str = "EMPTY"
    openai_api_base: str = "http://10.242.102.2:8001/v1"


async def generate_stream(
    user_input: str,
    openai_api_key: str,
    openai_api_base: str,
    reasoning_effort: str,
):
    """Generate streaming response from model"""

    messages = [
        {
            "role": "user",
            "content": user_input,
        }
    ]

    client = AsyncOpenAI(
        api_key=openai_api_key,
        base_url=openai_api_base,
    )

    models = await client.models.list()
    model = models.data[0].id

    stream = await client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,
        reasoning_effort=reasoning_effort,
    )

    async for chunk in stream:
        reasoning = getattr(chunk.choices[0].delta, "reasoning_content", None) or None
        content = getattr(chunk.choices[0].delta, "content", None) or None

        if reasoning is not None:
            data = {"type": "reasoning", "content": reasoning}
            yield f"data: {json.dumps(data)}\n\n"

        elif content is not None:
            data = {"type": "content", "content": content}
            yield f"data: {json.dumps(data)}\n\n"


@app.post("/inference")
async def inference(request: InferenceRequest):
    """
    Stream inference response in real-time using Server-Sent Events
    """
    return StreamingResponse(
        generate_stream(
            user_input=request.user_input,
            openai_api_key=request.openai_api_key,
            openai_api_base=request.openai_api_base,
            reasoning_effort=request.reasoning_effort,
        ),
        media_type="text/event-stream",
    )


@app.get("/")
async def root():
    """Serve the main UI"""
    index_path = Path(__file__).parent / "static" / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "UI not found. Please check static/index.html"}


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
