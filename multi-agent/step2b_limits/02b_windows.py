"""
Step 2b - How big is the context window of a real model? And how many contracts of 15,000 tokens fit into it?

The sizes are what each provider publishes for its own models, read on 31 December 2026. They change often: check the link.
No model needed. Run:  python3 step2b_limits/02b_windows.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import results  # noqa: E402

DOC, TASK, READ = 15_000, 5_000, "2026-12-31"
SOURCES = {
    "Claude": "https://platform.claude.com/docs/en/about-claude/models/overview", "OpenAI": "https://developers.openai.com/api/docs/models",
    "Gemini": "https://ai.google.dev/gemini-api/docs/models", "Grok": "https://docs.x.ai/developers/models",
    "DeepSeek": "https://api-docs.deepseek.com/quick_start/pricing", "Kimi": "https://platform.kimi.ai/docs/models",
    "Mistral": "https://docs.mistral.ai/getting-started/models/models_overview/", "ChatGPT app": "https://chatgpt.com/pricing",
    "Ollama": "https://ollama.com/library", "Ollama default": "https://docs.ollama.com/context-length"}
# where it runs, provider, models, tokens, note
WINDOWS = [
    ("cloud", "Claude", "Fable 5.2, Opus 5.6, Sonnet 5.6, Haiku 5.5", 1_000_000, "the current models"),
    ("cloud", "Claude", "Haiku 4.5, Opus 4.5", 200_000, "older; the size used in the picture above"),
    ("cloud", "OpenAI", "GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna", 1_050_000, "through the API; the ChatGPT app gives less"),
    ("cloud", "Gemini", "Gemini 4 Carbon, Neon, Helium, Hydrogen", 1_048_576, "input and output together"),
    ("cloud", "Gemini", "Gemini 3.8 Flash, 3.5 Flash-Lite, 3.1 Pro", 1_048_576, "input"),
    ("cloud", "Grok", "Grok 4.7, 4.6, 4.5", 500_000, "newer, but smaller than 4.3"),
    ("cloud", "Grok", "Grok 4.3, 4.20", 1_000_000, ""),
    ("cloud", "DeepSeek", "DeepSeek V4.1 Flash, V4 Pro", 1_000_000, ""),
    ("cloud", "Kimi", "Kimi K3.1 Pro, K3.2 Flash, K3", 1_000_000, ""),
    ("cloud", "Mistral", "Mistral Large 4", 1_000_000, ""),
    ("cloud", "Mistral", "Mistral Small 4", 256_000, ""),
    ("app", "ChatGPT app", "Free: Instant", 27_000, "the same company, a much smaller window"),
    ("app", "ChatGPT app", "Go and Plus: Instant", 54_000, ""),
    ("app", "ChatGPT app", "Pro: Instant", 128_000, ""),
    ("app", "ChatGPT app", "Go and Plus: Reasoning", 256_000, ""),
    ("app", "ChatGPT app", "Pro: Reasoning", 400_000, ""),
    ("local", "Ollama default", "any model, graphics memory under 24 GB", 4_000, "what you get if you change nothing"),
    ("local", "Ollama default", "any model, graphics memory 24 to 48 GB", 32_000, "set more with OLLAMA_CONTEXT_LENGTH"),
    ("local", "Ollama", "phi4", 16_000, ""),
    ("local", "Ollama", "mistral (7B)", 32_000, ""),
    ("local", "Ollama", "qwen3:8b, qwen3:14b, qwen3:32b", 40_000, ""),
    ("local", "Ollama", "llama3.2, llama3.1, gpt-oss", 128_000, "llama3.2 is the small model of this lab"),
    ("local", "Ollama", "deepseek-r1:671b", 160_000, "the smaller sizes: 128K"),
    ("local", "Ollama", "qwen3:30b, qwen3.5, qwen3.6, qwen3.8", 256_000, "qwen3:30b is the strong model of this lab"),
    ("local", "Ollama", "llama4 (16x17b)", 10_000_000, "the biggest here; 67 GB to download")]


def fits(window: int) -> int:
    return max(0, (window - TASK) // DOC)


if __name__ == "__main__":
    print(f"{'provider':15} {'model':58} {'window':>11} {'contracts that fit':>19}")
    for _, provider, model, window, _ in WINDOWS:
        print(f"{provider:15} {model:58} {window:>11,} {fits(window):>19}")
    print("\nAll of this is the MAXIMUM. The system prompt, the tools, the chat and the answer use the same window.")
    results.save("02b_windows", {"read": READ, "doc": DOC, "task": TASK, "sources": SOURCES,
                                 "rows": [{"where": w, "provider": p, "model": m, "window": n, "fits": fits(n), "note": t} for w, p, m, n, t in WINDOWS]})
