import os
from typing import TypeVar

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()
PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
T = TypeVar("T", bound=BaseModel)


async def complete(system: str, user: str, schema: type[T]) -> T:
    """Return a validated answer from the chosen model."""
    if PROVIDER == "anthropic":
        from anthropic import AsyncAnthropic

        response = await AsyncAnthropic(max_retries=3).messages.parse(
            model=os.getenv("MODEL", "claude-haiku-5-5"), max_tokens=4000,
            system=system, messages=[{"role": "user", "content": user}],
            output_format=schema,
        )
        if response.parsed_output is None:
            raise RuntimeError("No valid answer")
        return response.parsed_output

    async with httpx.AsyncClient(timeout=300) as client:
        reply = await client.post("http://127.0.0.1:11434/api/chat", json={
            "model": os.getenv("MODEL", "qwen2.5:7b"),
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "format": schema.model_json_schema(),
            "stream": False,
            "options": {"temperature": 0, "num_ctx": 8192},
        })
        reply.raise_for_status()
        return schema.model_validate_json(reply.json()["message"]["content"])
