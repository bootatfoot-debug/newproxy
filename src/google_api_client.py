import httpx
import json
import logging
from typing import AsyncGenerator, Dict, Any
from . import config
from . import auth

logger = logging.getLogger(__name__)

class GoogleAPIClient:
    def __init__(self):
        self.base_url = config.GOOGLE_API_BASE

    async def generate_content(self, model: str, payload: Dict[str, Any], stream: bool = False) -> AsyncGenerator[bytes, None] | Dict[str, Any]:
        """
        Sends a request to the Gemini API (streamGenerateContent or generateContent).
        """
        headers = auth.get_auth_headers()
        headers["User-Agent"] = config.USER_AGENT
        headers["Content-Type"] = "application/json"

        method = "streamGenerateContent" if stream else "generateContent"
        # Construct the full URL. 
        # Note: cloudcode-pa.googleapis.com often uses a specific path structure.
        # Typically: /v1/projects/{project}/locations/{location}/publishers/google/models/{model}:{method}
        # Or simpler: /v1/models/{model}:{method} depending on the specific internal endpoint.
        # Based on gemini-cli typical usage, we'll try the direct model endpoint first.
        
        url = f"{self.base_url}/models/{model}:{method}?alt=sse" if stream else f"{self.base_url}/models/{model}:{method}"

        # If using standard Vertex AI paths, it would be different, but for this specific 
        # 'cloudcode-pa' endpoint, we might need to adjust based on real traffic. 
        # For now, we assume the simple /models/ path.

        async with httpx.AsyncClient() as client:
            if stream:
                async with client.stream("POST", url, headers=headers, json=payload, timeout=60.0) as response:
                    if response.status_code != 200:
                        error_content = await response.aread()
                        logger.error(f"Upstream Error {response.status_code}: {error_content}")
                        raise Exception(f"Google API Error: {response.status_code} - {error_content.decode()}")

                    async for line in response.aiter_lines():
                        if line:
                            yield line
            else:
                response = await client.post(url, headers=headers, json=payload, timeout=60.0)
                if response.status_code != 200:
                    logger.error(f"Upstream Error {response.status_code}: {response.text}")
                    raise Exception(f"Google API Error: {response.status_code} - {response.text}")
                return response.json()
