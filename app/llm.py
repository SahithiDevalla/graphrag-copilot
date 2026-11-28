import time
from litellm import completion
from app.config import LLM_MODEL, LLM_API_KEY, LLM_FALLBACK_MODEL


def _try_model(model: str, messages: list, api_key: str = None,
               timeout: int = 30) -> str:
    """Call one LLM. Raises on failure."""
    kwargs = {"model": model, "messages": messages, "timeout": timeout}
    if api_key:
        kwargs["api_key"] = api_key
    response = completion(**kwargs)
    return response.choices[0].message.content


def ask_llm(system_prompt: str, user_prompt: str) -> str:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    # Layer 1: Primary (Groq) — try twice
    for attempt in (1, 2):
        try:
            return _try_model(LLM_MODEL, messages, api_key=LLM_API_KEY)
        except Exception as e:
            print(f"[Primary attempt {attempt} failed: {type(e).__name__}: {e}]")
            if attempt == 1:
                time.sleep(1)

    # Layer 2: Fallback (Ollama)
    try:
        print(f"[Falling back to {LLM_FALLBACK_MODEL}]")
        return _try_model(LLM_FALLBACK_MODEL, messages)
    except Exception as e:
        print(f"[Fallback failed: {type(e).__name__}: {e}]")

    # Layer 3: Graceful failure — never crash
    return ("I'm having trouble connecting to the language model "
            "right now. Please try again in a moment.")