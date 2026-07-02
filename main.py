"""
First version: loads API key from .env, queries OpenRouter (Claude Opus 4),
and prints the answer.
"""

import os
import time
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load environment variables from .env file
load_dotenv()

# 2. Read the API key (set in .env as OPENROUTER_API_KEY)
api_key = os.getenv("OPENROUTER_API_KEY")

# 3. Create an OpenAI-compatible client pointed at OpenRouter's endpoint
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
    timeout=60,
)

# Models from the spec
MODELS = [
    "deepseek/deepseek-r1",
    "qwen/qwen3.5-27b",
]

# Pricing per million tokens (USD) — from OpenRouter's API
PRICES = {
    "deepseek/deepseek-r1": {"input": 0.70, "output": 2.50},
    "qwen/qwen3.5-27b":    {"input": 0.195, "output": 1.56},
}


def ask(question: str, model: str) -> dict:
    """
    Send a question to the given model, time the call, read token
    usage, estimate cost, and return a dict with all four values.
    """
    start = time.time()
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": question},
        ],
    )
    elapsed = time.time() - start

    answer = response.choices[0].message.content
    usage = response.usage
    in_tokens = usage.prompt_tokens
    out_tokens = usage.completion_tokens

    # Cost = (in_tokens * in_price + out_tokens * out_price) / 1_000_000
    p = PRICES[model]
    cost = (in_tokens * p["input"] + out_tokens * p["output"]) / 1_000_000

    return {
        "answer": answer,
        "latency_s": round(elapsed, 2),
        "tokens_in": in_tokens,
        "tokens_out": out_tokens,
        "cost_usd": round(cost, 6),
    }


if __name__ == "__main__":
    # 4. Loop over models, ask the hardcoded question, collect results
    question = "What is the capital of France?"
    results = []
    for model in MODELS:
        try:
            results.append((model, ask(question, model), None))
        except Exception as e:
            results.append((model, None, str(e)))

    # 5. Print a clean side-by-side comparison table
    print("Comparison: " + question)
    print()
    header = f"{'Model':<26} {'Answer (preview)':<50} {'Latency':<10} {'Cost':<12}"
    sep = "-" * len(header)
    print(header)
    print(sep)
    for model, res, err in results:
        if err:
            print(f"{model:<26} {'ERROR: ' + err:<50} {'--':<10} {'--':<12}")
        else:
            preview = res["answer"][:47].replace("\n", " ") + ("..." if len(res["answer"]) > 47 else "")
            lat = f"{res['latency_s']}s"
            cost = f"${res['cost_usd']}"
            print(f"{model:<26} {preview:<50} {lat:<10} {cost:<12}")
        print(sep)
