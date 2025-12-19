# Gemini CLI Proxy for Claude Code

This project acts as a bridge, allowing you to use your **Gemini Pro** subscription (via the official Gemini CLI authentication) as the backend for **Claude Code**.

It intercepts Anthropic-format API requests (from Claude Code) and translates them into Google Gemini API requests, handling the authentication using your local Google Cloud credentials.

## Architecture

*   **Client**: Claude Code CLI (configured to point to this proxy).
*   **Proxy**: FastAPI application that:
    *   Translates Anthropic `/v1/messages` JSON payload -> Gemini `generateContent` payload.
    *   Translates Gemini's streaming response -> Anthropic Server-Sent Events (SSE).
    *   Uses `google-auth` to piggyback on your local `gcloud` or Gemini CLI credentials.
*   **Backend**: Google Cloud Gemini API (`cloudcode-pa.googleapis.com`).

## Prerequisites

1.  **Python 3.9+**
2.  **Google Cloud SDK** (`gcloud`) installed and authenticated.
3.  **Claude Code** installed.

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd <repo-name>
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Authenticate with Google:**
    Ensure you have Application Default Credentials set up. This is usually done via:
    ```bash
    gcloud auth application-default login
    ```
    Or, if you are using the Gemini CLI, ensure its credentials are valid.

## Usage

1.  **Start the Proxy Server:**
    ```bash
    python -m src.main
    ```
    The server will start on `http://127.0.0.1:8000`.

2.  **Configure Claude Code:**
    Set the environment variables to point Claude Code to your local proxy. You can set a dummy API key as the proxy handles the real auth.
    ```bash
    export ANTHROPIC_BASE_URL="http://127.0.0.1:8000"
    export ANTHROPIC_API_KEY="dummy-key"
    ```

3.  **Run Claude Code:**
    ```bash
    claude
    ```
    Claude Code will now "think" with Gemini models.

## Configuration

*   **Model Mapping**: Check `src/config.py` to see how Anthropic models (like `claude-3-5-sonnet`) are mapped to Gemini models (like `gemini-1.5-pro-002`). You can modify this map to change which Gemini model is used.
*   **Port/Host**: Configurable in `src/config.py`.

## Project Structure

*   `src/main.py`: Entry point for the FastAPI server.
*   `src/anthropic_routes.py`: Handles the `/v1/messages` endpoint.
*   `src/anthropic_transformers.py`: Logic for converting JSON and streams between Anthropic and Gemini formats.
*   `src/google_api_client.py`: Handles HTTP communication with Google's API.
*   `src/auth.py`: Manages Google authentication.
*   `src/config.py`: Configuration settings and model maps.

## Development

To run the server with hot-reloading enabled (for development):
```bash
uvicorn src.main:app --reload
```