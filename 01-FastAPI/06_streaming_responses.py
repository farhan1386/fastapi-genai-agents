import asyncio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI(title="AI Token Streaming API")


async def fake_ai_stream(prompt: str):
    reply = f"You asked about '{prompt}'. Here is a live streamed response from FastAPI!"
    for word in reply.split(" "):
        yield f"{word} "
        await asyncio.sleep(0.2)


@app.get("/chat/stream")
async def stream_chat(prompt: str = "Python") -> StreamingResponse:
    return StreamingResponse(fake_ai_stream(prompt), media_type="text/plain")


async def sse_event_stream(prompt: str):
    steps = ("Thinking...", "Analyzing...", f"Done: {prompt}")
    for step in steps:
        yield f"data: {step}\n\n"
        await asyncio.sleep(0.4)


@app.get("/chat/sse")
async def stream_sse(prompt: str = "Agentic AI") -> StreamingResponse:
    return StreamingResponse(sse_event_stream(prompt), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)