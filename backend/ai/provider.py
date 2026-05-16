"""
AI Provider Layer — swap any LLM with one env variable.

Set in backend/.env:
    AI_PROVIDER=claude      (default, Anthropic)
    AI_PROVIDER=openai      (GPT-4o)
    AI_PROVIDER=gemini      (Google Gemini 1.5 Pro)
    AI_PROVIDER=groq        (Groq — free tier, very fast)
    AI_PROVIDER=ollama      (local, 100% free, no API key)

Then set the matching key:
    ANTHROPIC_API_KEY=sk-ant-...
    OPENAI_API_KEY=sk-...
    GEMINI_API_KEY=AIza...
    GROQ_API_KEY=gsk_...
    OLLAMA_MODEL=llama3      (no key needed, runs on your machine)
"""

import os
from dotenv import load_dotenv

load_dotenv()

AI_PROVIDER = os.getenv("AI_PROVIDER", "claude").lower()


# ─── Unified call ────────────────────────────────────────────────────────────

def chat(system: str, user: str, max_tokens: int = 500) -> str:
    """
    Single function to call any configured AI provider.
    Returns the response text as a plain string.
    Raises on network/auth errors so callers can handle gracefully.
    """
    if AI_PROVIDER == "claude":
        return _call_claude(system, user, max_tokens)
    elif AI_PROVIDER == "openai":
        return _call_openai(system, user, max_tokens)
    elif AI_PROVIDER == "gemini":
        return _call_gemini(system, user, max_tokens)
    elif AI_PROVIDER == "groq":
        return _call_groq(system, user, max_tokens)
    elif AI_PROVIDER == "ollama":
        return _call_ollama(system, user, max_tokens)
    else:
        raise ValueError(f"Unknown AI_PROVIDER='{AI_PROVIDER}'. Choose: claude, openai, gemini, groq, ollama")


# ─── Claude (Anthropic) ───────────────────────────────────────────────────────

def _call_claude(system: str, user: str, max_tokens: int) -> str:
    import anthropic
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    model  = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5")
    msg = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return msg.content[0].text.strip()


# ─── OpenAI (GPT-4o, GPT-4-turbo, GPT-3.5) ──────────────────────────────────

def _call_openai(system: str, user: str, max_tokens: int) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    model  = os.getenv("OPENAI_MODEL", "gpt-4o")
    resp = client.chat.completions.create(
        model=model,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ],
    )
    return resp.choices[0].message.content.strip()


# ─── Google Gemini ────────────────────────────────────────────────────────────

def _call_gemini(system: str, user: str, max_tokens: int) -> str:
    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
    model = genai.GenerativeModel(
        model_name=model_name,
        system_instruction=system,
    )
    resp = model.generate_content(
        user,
        generation_config=genai.types.GenerationConfig(max_output_tokens=max_tokens),
    )
    return resp.text.strip()


# ─── Groq (free tier, blazing fast) ──────────────────────────────────────────

def _call_groq(system: str, user: str, max_tokens: int) -> str:
    from groq import Groq
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    model  = os.getenv("GROQ_MODEL", "llama3-70b-8192")
    resp = client.chat.completions.create(
        model=model,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system},
            {"role": "user",   "content": user},
        ],
    )
    return resp.choices[0].message.content.strip()


# ─── Ollama (local, 100% free, no API key) ───────────────────────────────────

def _call_ollama(system: str, user: str, max_tokens: int) -> str:
    """
    Requires Ollama running locally: https://ollama.ai
    Install a model first:  ollama pull llama3
    Then set in .env:       AI_PROVIDER=ollama
                            OLLAMA_MODEL=llama3
    """
    import httpx
    model    = os.getenv("OLLAMA_MODEL", "llama3")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    resp = httpx.post(
        f"{base_url}/api/chat",
        json={
            "model": model,
            "stream": False,
            "options": {"num_predict": max_tokens},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
        },
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


# ─── Provider info (shown on startup) ────────────────────────────────────────

def get_provider_info() -> dict:
    models = {
        "claude": os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5"),
        "openai": os.getenv("OPENAI_MODEL", "gpt-4o"),
        "gemini": os.getenv("GEMINI_MODEL", "gemini-1.5-pro"),
        "groq":   os.getenv("GROQ_MODEL",   "llama3-70b-8192"),
        "ollama": os.getenv("OLLAMA_MODEL",  "llama3"),
    }
    return {
        "provider": AI_PROVIDER,
        "model":    models.get(AI_PROVIDER, "unknown"),
        "free":     AI_PROVIDER in ("ollama", "groq"),
    }
