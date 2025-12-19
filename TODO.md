# TODO: Gemini CLI Proxy for Claude Code

## Project Status
**Completeness: ~70%** - Functional for basic use but not production-ready.

**Strengths**: Core translation logic works, good documentation, clean module separation.

**Weaknesses**: Missing critical endpoints, security issues, no tests, minimal error handling.

## High Priority (Must-Have)

### 1. Add `/v1/models` endpoint
- **Problem**: Claude Code expects this endpoint for model discovery
- **Implementation**: Create endpoint that returns available models from `config.MODEL_MAP`
- **Files**: Create new route file or add to `anthropic_routes.py`

### 2. Implement proper token counting
- **Problem**: `input_tokens` and `output_tokens` are hardcoded to 0
- **Implementation**: Estimate tokens using tokenizer or track approximate counts
- **Files**: `anthropic_transformers.py:86, 159, 196-197`

### 3. Add input validation with Pydantic models
- **Problem**: No validation of incoming Anthropic request structure
- **Implementation**: Create Pydantic models for Anthropic request/response formats
- **Files**: New `models.py` or update `anthropic_routes.py`

### 4. Fix CORS configuration
- **Problem**: CORS allows all origins (`allow_origins=["*"]`) - dangerous for production
- **Implementation**: Restrict origins via environment variable or configuration
- **Files**: `main.py:21`

### 5. Add basic error mapping
- **Problem**: Google API errors not properly transformed to Anthropic error format
- **Implementation**: Map common Google API errors to Anthropic error types
- **Files**: `anthropic_routes.py:52-54`, `google_api_client.py:40, 50`

## Medium Priority (Should-Have)

### 6. Write unit tests
- **Files to test first**: `anthropic_transformers.py` and `google_api_client.py`
- **Test framework**: pytest
- **Coverage**: Request/response transformation, streaming, error handling

### 7. Add configuration via environment variables
- **Problem**: Hardcoded API endpoints and settings
- **Implementation**: Use `python-dotenv` for `.env` file support
- **Files**: `config.py`, create `.env.example`

### 8. Implement rate limiting
- **Problem**: No protection against abuse or excessive requests
- **Implementation**: Add rate limiting middleware (e.g., `slowapi`)
- **Files**: New middleware or update `main.py`

### 9. Create Dockerfile
- **Problem**: Missing containerization support
- **Implementation**: Create Dockerfile with Python 3.9+, dependencies
- **Files**: `Dockerfile`, `.dockerignore`

### 10. Add request logging middleware
- **Problem**: Basic logging only shows method/URL/status
- **Implementation**: Detailed request/response logging (headers, body size, duration)
- **Files**: Update `main.py:35-40` or create separate middleware

## Low Priority (Nice-to-Have)

### 11. Add OpenAPI documentation
- **Problem**: No auto-generated API documentation
- **Implementation**: Use FastAPI's built-in OpenAPI support
- **Files**: Add docstrings to route functions, update `main.py:16`

### 12. Implement response caching
- **Problem**: Identical requests hit Google API every time
- **Implementation**: Cache responses for identical requests (time-based or LRU)
- **Files**: New caching module or middleware

### 13. Add comprehensive health checks
- **Problem**: Only basic `/health` endpoint
- **Implementation**: Add readiness/liveness probes, dependency checks (Google auth)
- **Files**: Update `main.py:30-32` or create health module

### 14. Create package configuration
- **Problem**: Missing `setup.py` or `pyproject.toml`
- **Implementation**: Create Python package configuration for distribution
- **Files**: `pyproject.toml` (preferred) or `setup.py`

### 15. Add monitoring
- **Problem**: No metrics, tracing, or alerting
- **Implementation**: Add Prometheus metrics, OpenTelemetry tracing
- **Files**: New monitoring module

## Technical Debt to Address

### Code Quality Issues
1. **Generic Exception handling** - Use specific exception types
2. **Synchronous auth in async context** - `get_auth_headers()` is synchronous
3. **Hardcoded timeout** - 60-second timeout in `google_api_client.py`
4. **Comment indicates uncertainty** about URL structure (lines 24-33 in `google_api_client.py`)

### Missing Features from Reference Architecture
Comparing with `geminicliap.md` reference:
- Dual API support (OpenAI + native Gemini endpoints)
- Multiple model variants (-search, -nothinking, -maxthinking)
- Full multimodal support
- Multiple authentication methods
- Deployment-ready configuration

## Next Steps
1. **Start with the `/v1/models` endpoint** - This is blocking Claude Code integration
2. **Add Pydantic models** for request/response validation
3. **Write basic tests** to ensure existing functionality works
4. **Secure CORS configuration** before any public deployment

---
*Generated from project review on 2025-12-19*