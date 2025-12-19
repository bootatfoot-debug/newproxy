import json
import time
import uuid
from typing import Dict, Any, List, AsyncGenerator
from . import config

def transform_request(anthropic_body: Dict[str, Any]) -> Dict[str, Any]:
    """
    Converts an Anthropic /v1/messages request to a Gemini generateContent request.
    """
    
    # 1. Map System Prompt
    system_instruction = None
    if "system" in anthropic_body:
        # Anthropic system can be string or list of blocks
        sys_content = anthropic_body["system"]
        if isinstance(sys_content, str):
             system_instruction = {"parts": [{"text": sys_content}]}
        elif isinstance(sys_content, list):
             # basic text extraction from blocks
             text_parts = [b["text"] for b in sys_content if b.get("type") == "text"]
             system_instruction = {"parts": [{"text": "".join(text_parts)}]}

    # 2. Map Messages
    contents = []
    for msg in anthropic_body.get("messages", []):
        role = "user" if msg["role"] == "user" else "model"
        
        parts = []
        content = msg["content"]
        if isinstance(content, str):
            parts.append({"text": content})
        elif isinstance(content, list):
            for block in content:
                if block["type"] == "text":
                    parts.append({"text": block["text"]})
                elif block["type"] == "image":
                    # Handle image (base64)
                    source = block.get("source", {})
                    if source.get("type") == "base64":
                        parts.append({
                            "inline_data": {
                                "mime_type": source.get("media_type"),
                                "data": source.get("data")
                            }
                        })
        
        contents.append({"role": role, "parts": parts})

    # 3. Map Configuration
    generation_config = {
        "temperature": anthropic_body.get("temperature", 1.0),
        "max_output_tokens": anthropic_body.get("max_tokens", 8192),
        "top_p": anthropic_body.get("top_p", 0.95),
        "stop_sequences": anthropic_body.get("stop_sequences", [])
    }

    gemini_payload = {
        "contents": contents,
        "generation_config": generation_config,
        "safety_settings": config.SAFETY_SETTINGS
    }

    if system_instruction:
        gemini_payload["system_instruction"] = system_instruction

    return gemini_payload

async def transform_streaming_response(gemini_stream: AsyncGenerator[bytes, None], model: str) -> AsyncGenerator[str, None]:
    """
    Yields Server-Sent Events (SSE) compatible with Anthropic's streaming format.
    """
    msg_id = f"msg_{uuid.uuid4()}"
    
    # 1. message_start
    start_event = {
        "type": "message_start",
        "message": {
            "id": msg_id,
            "type": "message",
            "role": "assistant",
            "content": [],
            "model": model,
            "stop_reason": None,
            "stop_sequence": None,
            "usage": {"input_tokens": 0, "output_tokens": 0} # Placeholder usage
        }
    }
    yield f"event: message_start\ndata: {json.dumps(start_event)}\n\n"

    # 2. content_block_start
    block_start = {
        "type": "content_block_start",
        "index": 0,
        "content_block": {
            "type": "text",
            "text": ""
        }
    }
    yield f"event: content_block_start\ndata: {json.dumps(block_start)}\n\n"

    # 3. Stream Deltas
    text_buffer = ""
    async for line in gemini_stream:
        line_str = line.decode('utf-8').strip()
        if not line_str.startswith("data: "):
            continue
            
        data_str = line_str[6:] # Remove "data: "
        if data_str == "[DONE]":
            break
            
        try:
            chunk = json.loads(data_str)
            # Gemini structure: candidates[0].content.parts[0].text
            candidate = chunk.get("candidates", [{}])[0]
            parts = candidate.get("content", {}).get("parts", [])
            
            text_chunk = ""
            for part in parts:
                if "text" in part:
                    text_chunk += part["text"]
            
            if text_chunk:
                delta_event = {
                    "type": "content_block_delta",
                    "index": 0,
                    "delta": {
                        "type": "text_delta",
                        "text": text_chunk
                    }
                }
                yield f"event: content_block_delta\ndata: {json.dumps(delta_event)}\n\n"

            # Check for finish reason in this chunk
            finish_reason = candidate.get("finishReason")
            if finish_reason and finish_reason != "STOP": 
                # Map Gemini finish reasons if needed, but standard stop is handled at end
                pass

        except json.JSONDecodeError:
            continue

    # 4. content_block_stop
    block_stop = {
        "type": "content_block_stop",
        "index": 0
    }
    yield f"event: content_block_stop\ndata: {json.dumps(block_stop)}\n\n"

    # 5. message_delta (Usage and Stop Reason)
    msg_delta = {
        "type": "message_delta",
        "delta": {
            "stop_reason": "end_turn",
            "stop_sequence": None
        },
        "usage": {
            "output_tokens": 0 # Placeholder
        }
    }
    yield f"event: message_delta\ndata: {json.dumps(msg_delta)}\n\n"

    # 6. message_stop
    msg_stop = {"type": "message_stop"}
    yield f"event: message_stop\ndata: {json.dumps(msg_stop)}\n\n"

def transform_response(gemini_response: Dict[str, Any], model: str) -> Dict[str, Any]:
    """
    Converts a complete Gemini response to an Anthropic /v1/messages response.
    """
    msg_id = f"msg_{uuid.uuid4()}"
    
    content_text = ""
    candidates = gemini_response.get("candidates", [])
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        for part in parts:
            if "text" in part:
                content_text += part["text"]

    return {
        "id": msg_id,
        "type": "message",
        "role": "assistant",
        "model": model,
        "content": [
            {
                "type": "text",
                "text": content_text
            }
        ],
        "stop_reason": "end_turn",
        "stop_sequence": None,
        "usage": {
            "input_tokens": 0, # Placeholder
            "output_tokens": 0
        }
    }
