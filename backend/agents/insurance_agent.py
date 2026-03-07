"""
Georgia Insurance AI Agent — Core Claude Integration
Handles conversation, tool calls, and streaming responses
"""
import anthropic
import json
import os
from typing import AsyncGenerator
from dotenv import load_dotenv
from agents.prompts import SYSTEM_PROMPT, FEW_SHOT_EXAMPLES
from agents.tools import TOOL_DEFINITIONS, execute_tool

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL = "claude-sonnet-4-6"


async def run_agent_stream(
    messages: list[dict],
    session_context: dict = None
) -> AsyncGenerator[str, None]:
    """
    Runs the insurance agent with full streaming support.
    Yields SSE-formatted strings for the frontend.
    
    Handles multi-turn tool use in a streaming loop.
    """
    # Prepend few-shot examples to seed good behavior
    full_messages = FEW_SHOT_EXAMPLES + messages

    # Add session context to system if provided
    system = SYSTEM_PROMPT
    if session_context:
        context_str = "\n\n## Current Session Context\n"
        if session_context.get("zip_code"):
            context_str += f"- User ZIP code: {session_context['zip_code']}\n"
        if session_context.get("coverage_type"):
            context_str += f"- Primary interest: {session_context['coverage_type']}\n"
        system = SYSTEM_PROMPT + context_str

    # Keep looping until we get a final response (handles tool use)
    current_messages = full_messages.copy()
    
    while True:
        # Collect streamed response chunks
        response_text = ""
        tool_calls = []
        stop_reason = None

        with client.messages.stream(
            model=MODEL,
            max_tokens=1024,
            system=system,
            messages=current_messages,
            tools=TOOL_DEFINITIONS,
        ) as stream:
            for event in stream:
                if hasattr(event, "type"):
                    if event.type == "content_block_delta":
                        if hasattr(event.delta, "text"):
                            chunk = event.delta.text
                            response_text += chunk
                            # Stream text chunks to frontend
                            yield f"data: {json.dumps({'type': 'text', 'content': chunk})}\n\n"

                    elif event.type == "message_delta":
                        if hasattr(event.delta, "stop_reason"):
                            stop_reason = event.delta.stop_reason

            # Get full message after stream closes
            final_message = stream.get_final_message()

        # Handle tool use
        if stop_reason == "tool_use":
            tool_results = []
            tool_uses = [b for b in final_message.content if b.type == "tool_use"]

            for tool_use in tool_uses:
                tool_name = tool_use.name
                tool_input = tool_use.input

                # Signal tool call to frontend
                yield f"data: {json.dumps({'type': 'tool_call', 'tool': tool_name, 'input': tool_input})}\n\n"

                # Execute the tool
                result = execute_tool(tool_name, tool_input)

                # Special: capture_lead signals frontend to show modal
                if tool_name == "capture_lead":
                    yield f"data: {json.dumps({'type': 'lead_capture', 'data': result})}\n\n"

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": json.dumps(result)
                })

            # Add assistant response + tool results to messages and continue
            current_messages = current_messages + [
                {"role": "assistant", "content": final_message.content},
                {"role": "user", "content": tool_results}
            ]
            # Continue the loop to get Claude's response after tool results

        else:
            # End of conversation turn
            yield f"data: {json.dumps({'type': 'done', 'full_text': response_text})}\n\n"
            break


def run_agent_sync(messages: list[dict], session_context: dict = None) -> dict:
    """
    Synchronous version for non-streaming use cases (webhooks, testing)
    """
    full_messages = FEW_SHOT_EXAMPLES + messages
    system = SYSTEM_PROMPT

    current_messages = full_messages.copy()
    final_text = ""
    all_tool_calls = []

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=system,
            messages=current_messages,
            tools=TOOL_DEFINITIONS,
        )

        text_blocks = [b.text for b in response.content if b.type == "text"]
        final_text += " ".join(text_blocks)

        if response.stop_reason == "tool_use":
            tool_uses = [b for b in response.content if b.type == "tool_use"]
            tool_results = []

            for tool_use in tool_uses:
                result = execute_tool(tool_use.name, tool_use.input)
                all_tool_calls.append({"tool": tool_use.name, "result": result})
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": json.dumps(result)
                })

            current_messages = current_messages + [
                {"role": "assistant", "content": response.content},
                {"role": "user", "content": tool_results}
            ]
        else:
            break

    return {
        "text": final_text,
        "tool_calls": all_tool_calls,
        "stop_reason": response.stop_reason
    }
