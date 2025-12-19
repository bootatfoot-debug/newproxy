from fastapi import APIRouter, Header, Request, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from typing import Optional, Dict, Any
import logging
from . import config
from . import anthropic_transformers
from .google_api_client import GoogleAPIClient

router = APIRouter()
logger = logging.getLogger(__name__)
client = GoogleAPIClient()

@router.post("/v1/messages")
async def create_message(request: Request):
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    # 1. Determine Model
    requested_model = body.get("model", "")
    target_model = config.MODEL_MAP.get(requested_model, config.DEFAULT_GEMINI_MODEL)
    logger.info(f"Proxying request: {requested_model} -> {target_model}")

    # 2. Transform Request
    try:
        gemini_payload = anthropic_transformers.transform_request(body)
    except Exception as e:
        logger.error(f"Transformation Error: {e}")
        raise HTTPException(status_code=400, detail=f"Request transformation failed: {str(e)}")

    # 3. Handle Streaming vs Non-Streaming
    stream = body.get("stream", False)

    try:
        if stream:
            # Get the generator from the client
            upstream_generator = client.generate_content(target_model, gemini_payload, stream=True)
            
            # Transform the stream
            response_generator = anthropic_transformers.transform_streaming_response(upstream_generator, requested_model)
            
            return StreamingResponse(
                response_generator, 
                media_type="text/event-stream"
            )
        else:
            gemini_response = await client.generate_content(target_model, gemini_payload, stream=False)
            anthropic_response = anthropic_transformers.transform_response(gemini_response, requested_model)
            return JSONResponse(content=anthropic_response)

    except Exception as e:
        logger.error(f"Upstream Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
