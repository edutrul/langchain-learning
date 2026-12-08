"""Measure elapsed time; distinguish token reports, missing usage and cost."""

import argparse
from decimal import Decimal
import os
from time import perf_counter

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.messages import AIMessage
from langsmith import tracing_context


def usage_summary(message: AIMessage, input_rate=None, output_rate=None) -> dict:
    usage = message.usage_metadata
    if usage is None:
        return {"input_tokens": None, "output_tokens": None, "total_tokens": None,
                "estimated_usd": None}
    cost = None
    if input_rate is not None and output_rate is not None:
        # Rates are USD per million tokens, explicitly supplied by the caller.
        cost = (Decimal(usage["input_tokens"]) * Decimal(input_rate)
                + Decimal(usage["output_tokens"]) * Decimal(output_rate)) / Decimal(1_000_000)
    return {"input_tokens": usage["input_tokens"], "output_tokens": usage["output_tokens"],
            "total_tokens": usage["total_tokens"], "estimated_usd": cost}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ollama", action="store_true", help="Use an already installed local model")
    args = parser.parse_args()
    start = perf_counter()
    with tracing_context(enabled=False):
        if args.ollama:
            from langchain_ollama import ChatOllama
            message = ChatOllama(model=os.getenv("OLLAMA_MODEL", "gemma3:4b"), temperature=0,
                                 num_predict=80, client_kwargs={"timeout": 120}).invoke("What is 2 plus 3?")
        else:
            message = AIMessage(content="5", usage_metadata={
                "input_tokens": 100, "output_tokens": 20, "total_tokens": 120,
            })
    elapsed_ms = (perf_counter() - start) * 1000
    print("Question: What is 2 plus 3?")
    print("Mode:", "local Ollama" if args.ollama else "scripted usage fixture")
    print("Usage:", usage_summary(message))
    print("Elapsed milliseconds:", round(elapsed_ms, 3))
    if not args.ollama:
        # Fictional example rates, not a model price or an actual charge.
        print("Fictional estimate USD:", usage_summary(message, "1", "2")["estimated_usd"])
    print("Missing usage:", usage_summary(AIMessage(content="No provider usage report")))


if __name__ == "__main__":
    main()
