"""
ollama_langfuse.py

Demonstrates local Ollama inference tracked via Langfuse running in Docker.

Requirements:
    pip install langfuse openai

Environment variables (or .env file):
    LANGFUSE_PUBLIC_KEY  - from Langfuse dashboard → Settings → API Keys
    LANGFUSE_SECRET_KEY  - from Langfuse dashboard → Settings → API Keys
    LANGFUSE_HOST        - http://localhost:3000  (default)
"""

import os
from openai import OpenAI
from langfuse import Langfuse
from langfuse.openai import openai as langfuse_openai  # drop-in patched client

from dotenv import load_dotenv

load_dotenv()

# ── 1. Configure Langfuse ────────────────────────────────────────────────────

langfuse = Langfuse(
    public_key=os.environ.get("LANGFUSE_PUBLIC_KEY"),
    secret_key=os.environ.get("LANGFUSE_SECRET_KEY"),
    host=os.environ.get("LANGFUSE_HOST", "http://localhost:3000"),
)

# ── 2. Configure Ollama client (OpenAI-compatible endpoint) ──────────────────

# langfuse_openai is a patched version of the openai library that
# automatically sends traces to Langfuse on every call.
client = langfuse_openai.OpenAI(
    base_url="http://localhost:11434/v1",  # Ollama's local API
    api_key="ollama",                       # Ollama doesn't need a real key
)

# ── 3. Run a simple chat completion ─────────────────────────────────────────

def ask(question: str, model: str = "llama3.2") -> str:
    """Send a question to Ollama and log the trace in Langfuse."""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are a concise assistant. Answer in 2-3 sentences.",
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        name="ollama-demo-trace",   # trace name visible in Langfuse UI
        temperature=0.7,
    )

    answer = response.choices[0].message.content
    return answer


# ── 4. Main ──────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    question = "What is observability in the context of LLMs?"

    print(f"Question: {question}\n")
    answer = ask(question)
    print(f"Answer:\n{answer}\n")

    # Flush buffered traces to Langfuse before the process exits
    langfuse.flush()

    print("✅ Trace sent to Langfuse → http://localhost:3000")