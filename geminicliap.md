  Overview                                                                                                      
                                                                                                                
  FastAPI proxy that converts Google's internal Gemini API into OpenAI-compatible and native Gemini endpoints, enabling use of Gemini models with existing OpenAI SDKs.
                                                                                                                
  Core Function                                                                                                 
                                                                                                                
  - Translates between OpenAI API format ↔ Gemini API format                                                    
  - Proxies requests to Google's internal cloudcode-pa.googleapis.com endpoint                                  
  - Adds synthetic model variants (-search, -nothinking, -maxthinking)                                          
  - Manages OAuth authentication matching gemini-cli workflow                                                   
                                                                                                                
  Architecture Components                                                                                       
                                                                                                                
  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐                                             
  │  Client Apps    │ →  │  geminicli2api  │ →  │  Google Gemini  │                                             
  │                 │    │     Proxy       │    │      API        │                                             
  └─────────────────┘    └─────────────────┘    └─────────────────┘                                             
         ↓                          ↓                      ↓                                                    
  • OpenAI SDK           • FastAPI (Python)       • cloudcode-pa.googleapis.com                                 
  • Gemini API Client    • Request/Response       • Internal Gemini endpoint                                    
                         • Transformation                                                                       
                                                                                                                
  Key Modules:                                                                                                  
  1. main.py - FastAPI app with CORS, startup auth, router setup                                                
  2. openai_routes.py - /v1/chat/completions, /v1/models endpoints                                              
  3. gemini_routes.py - /v1beta/models/* native Gemini proxy                                                    
  4. openai_transformers.py - Bidirectional format conversion                                                   
  5. google_api_client.py - HTTP communication with Google API                                                  
  6. auth.py - OAuth flow, credential management                                                                
  7. config.py - Constants, model definitions, variant generation                                               
                                                                                                                
  Data Flow                                                                                                     
                                                                                                                
  OpenAI → Gemini:                                                                                              
  OpenAI Request → openai_routes.py → openai_transformers.py →                                                  
  google_api_client.py → Google API                                                                             
                                                                                                                
  Response Path:                                                                                                
  Google API → google_api_client.py → openai_transformers.py →                                                  
  openai_routes.py → OpenAI Client                                                                              
                                                                                                                
  Native Gemini Proxy:                                                                                          
  Gemini Request → gemini_routes.py → google_api_client.py →                                                    
  Google API → Direct Response                                                                                  
                                                                                                                
  Key Features                                                                                                  
                                                                                                                
  - Dual API Support: OpenAI-compatible + native Gemini endpoints                                               
  - Streaming: Full SSE (Server-Sent Events) support                                                            
  - Multimodal: Text + image input/output conversion                                                            
  - Model Variants: Auto-generates -search, -nothinking, -maxthinking suffixes                                  
  - Multiple Auth: Bearer token, Basic Auth, query param, Google header                                         
  - Deployment Ready: Docker, Hugging Face Spaces, local Python                                                 
                                                                                                                
  Transformation Logic                                                                                          
                                                                                                                
  - Role Mapping: system→user, assistant→model                                                                  
  - Image Handling: Base64 data URIs ↔ Gemini inlineData                                                        
  - Parameter Mapping: temperature, max_tokens, stop sequences                                                  
  - Thinking Tokens: Separates reasoning into reasoning_content field                                           
                                                                                                                
  Target Users                                                                                                  
                                                                                                                
  - Developers wanting OpenAI SDK compatibility with Gemini models                                              
  - Teams needing centralized Gemini API access                                                                 
  - Applications leveraging Gemini's free quota through standard interfaces                                     
                                                                            
