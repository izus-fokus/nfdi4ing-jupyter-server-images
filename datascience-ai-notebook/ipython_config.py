c.AiMagics.max_history = 4
c.AiMagics.blocked_providers = ["gpt4all", "ollama"]
c.AiMagics.default_language_model = "openai-chat-custom:qwen3.8-27b"
c.AiMagics.aliases = {
    "qwen3": "openai-chat-custom:qwen3.8-27b"
}
c.AiMagics.model_parameters = {
    "openai-chat-custom:qwen3.8-27b": {
        "openai_api_base": "http://ai-proxy/v1"
    }
}
