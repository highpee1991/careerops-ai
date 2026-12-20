"""Transport contract. Application policy and validation stay in semantic."""

import json
from dataclasses import dataclass
from typing import Any, Protocol

import httpx


@dataclass(frozen=True)
class Completion:
    value: Any
    prompt_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None


class StructuredProvider(Protocol):
    model: str

    def complete(self, key: str, prompt: str, schema: dict[str, Any]) -> Completion: ...


class Gemini:
    model = "gemini-3.1-flash-lite"

    def complete(self, key: str, prompt: str, schema: dict[str, Any]) -> Completion:
        response = httpx.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent",
            headers={"x-goog-api-key": key},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "responseJsonSchema": schema,
                    "maxOutputTokens": 4096,
                    "thinkingConfig": {"thinkingLevel": "minimal"},
                },
            },
            trust_env=False,
            timeout=25,
        )
        response.raise_for_status()
        data = response.json()
        usage = data.get("usageMetadata", {})
        return Completion(
            json.loads(data["candidates"][0]["content"]["parts"][0]["text"]),
            usage.get("promptTokenCount"),
            usage.get("candidatesTokenCount"),
            usage.get("totalTokenCount"),
        )
