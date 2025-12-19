import os

# Server Configuration
HOST = "127.0.0.1"
PORT = 8000

# Google API Configuration
# This is the endpoint used by Gemini CLI / Cloud Code
GOOGLE_API_BASE = "https://cloudcode-pa.googleapis.com/v1"
USER_AGENT = "Mozilla/5.0 (compatible; Gemini-CLI-Proxy/1.0)"

# Model Mapping
# Maps Anthropic model names (requested by Claude Code) to Gemini model names
# You can adjust the target Gemini models based on what you have access to.
MODEL_MAP = {
    "claude-3-7-sonnet-20250219": "gemini-1.5-pro-002",
    "claude-3-5-sonnet-20241022": "gemini-1.5-pro-002",
    "claude-3-5-sonnet-20240620": "gemini-1.5-pro-002",
    "claude-3-opus-20240229": "gemini-1.5-pro-002",
    "claude-3-sonnet-20240229": "gemini-1.5-pro-002",
    "claude-3-haiku-20240307": "gemini-1.5-flash-002",
}

# Fallback model if specific map not found
DEFAULT_GEMINI_MODEL = "gemini-1.5-pro-002"

# Safety Settings (Block none to ensure coding tasks aren't interrupted)
SAFETY_SETTINGS = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
]
