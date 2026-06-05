"""
LLM provider abstraction. All agents call get_llm() — never hardcode a provider.
To switch: change ACTIVE_PROVIDER in .env and paste the corresponding API key.
"""

import os
from langchain_core.language_models.chat_models import BaseChatModel
from dotenv import load_dotenv

load_dotenv()

PROVIDER_MODELS = {
    # ── Free providers ────────────────────────────────────────────────────────
    "groq": {
        "model": "llama-3.3-70b-versatile",
        "description": "Groq LLaMA 3.3 70B — free, 100k tokens/day, fastest",
    },
    "openrouter": {
        "model": "openai/gpt-oss-120b:free",
        "description": "OpenRouter free — GPT-OSS 120B, ~7s/call, no card needed",
    },
    "together": {
        "model": "meta-llama/Llama-3.3-70B-Instruct-Turbo",
        "description": "Together AI — LLaMA 3.3 70B, $5 free credits",
    },
    "gemini": {
        "model": "gemini-2.0-flash",
        "description": "Google Gemini 2.0 Flash — free in supported regions",
    },
    # ── Paid providers ────────────────────────────────────────────────────────
    "anthropic": {
        "model": "claude-sonnet-4-6",
        "description": "Anthropic Claude Sonnet — paid",
    },
    "openai": {
        "model": "gpt-4o",
        "description": "OpenAI GPT-4o — paid",
    },
}


def get_llm(temperature: float = 0.7) -> BaseChatModel:
    """Return the configured LLM. Change ACTIVE_PROVIDER in .env to switch."""
    provider = os.getenv("ACTIVE_PROVIDER", "groq").lower()

    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=PROVIDER_MODELS["groq"]["model"],
            temperature=temperature,
            api_key=os.getenv("GROQ_API_KEY"),
        )

    if provider == "openrouter":
        # OpenRouter uses OpenAI-compatible API — no new packages needed
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=PROVIDER_MODELS["openrouter"]["model"],
            temperature=temperature,
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
            default_headers={
                "HTTP-Referer": "https://asvs.local",
                "X-Title": "ASVS Boardroom",
            },
        )

    if provider == "together":
        # Together AI uses OpenAI-compatible API — no new packages needed
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=PROVIDER_MODELS["together"]["model"],
            temperature=temperature,
            api_key=os.getenv("TOGETHER_API_KEY"),
            base_url="https://api.together.xyz/v1",
        )

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=PROVIDER_MODELS["gemini"]["model"],
            temperature=temperature,
            google_api_key=os.getenv("GEMINI_API_KEY"),
        )

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=PROVIDER_MODELS["anthropic"]["model"],
            temperature=temperature,
            api_key=os.getenv("ANTHROPIC_API_KEY"),
        )

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=PROVIDER_MODELS["openai"]["model"],
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY"),
        )

    raise ValueError(
        f"Unknown ACTIVE_PROVIDER='{provider}'. "
        f"Valid options: {list(PROVIDER_MODELS.keys())}"
    )


def get_active_provider_info() -> dict:
    provider = os.getenv("ACTIVE_PROVIDER", "groq").lower()
    return {"provider": provider, **PROVIDER_MODELS.get(provider, {})}
