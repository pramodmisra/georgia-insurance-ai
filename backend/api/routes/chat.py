"""
/api/chat — Streaming chat endpoint
Uses Server-Sent Events (SSE) for real-time streaming
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from models.lead import ChatRequest
from agents.insurance_agent import run_agent_stream
import json

router = APIRouter()


@router.post("")
async def chat(request: ChatRequest):
    """
    Main streaming chat endpoint.
    Returns SSE stream with text chunks and tool call events.
    
    Frontend connects via EventSource and listens for:
    - {type: "text", content: "..."} — text chunk to display
    - {type: "tool_call", tool: "...", input: {...}} — tool being called
    - {type: "lead_capture", data: {...}} — trigger lead capture modal
    - {type: "done", full_text: "..."} — response complete
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # Build messages array from history + new message
    messages = []
    for msg in request.conversation_history:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": request.message})

    async def event_stream():
        try:
            async for chunk in run_agent_stream(messages, request.context):
                yield chunk
        except Exception as e:
            error_event = json.dumps({"type": "error", "message": str(e)})
            yield f"data: {error_event}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )


@router.get("/health")
async def chat_health():
    return {"status": "ok", "agent": "Gia - Georgia Insurance Advisor"}
