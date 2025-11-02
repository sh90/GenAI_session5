from __future__ import annotations
import os, json, requests
from typing import Literal, Dict, List
from pydantic import BaseModel, ValidationError
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

Provider = Literal["openai", "ollama"]

class ChatError(RuntimeError): ...

class LLMClient:
    def __init__(
        self,
        provider: Provider | None = None,
        openai_model: str | None = None,
        ollama_model: str | None = None,
    ):
        self.provider: Provider = provider or os.getenv("PROVIDER", "openai")
        self.openai_model = openai_model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.ollama_model = ollama_model or os.getenv("OLLAMA_MODEL", "gemma:2b")

        if self.provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ChatError("OPENAI_API_KEY is missing")
            self._client = OpenAI(api_key=api_key)
        else:
            self._client = None
            self._ollama_url = "http://localhost:11434/api/chat"

    def chat_json(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        if self.provider == "openai":
            resp = self._client.chat.completions.create(
                model=self.openai_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )
            return resp.choices[0].message.content or ""
        # ollama
        r = requests.post(
            self._ollama_url,
            json={"model": self.ollama_model, "messages": messages, "stream": False},
            timeout=60,
        )
        r.raise_for_status()
        return r.json().get("message", {}).get("content", "") or ""

    def chat_text(self, messages: List[Dict[str, str]], temperature: float = 0.3) -> str:
        if self.provider == "openai":
            resp = self._client.chat.completions.create(
                model=self.openai_model,
                messages=messages,
                temperature=temperature,
            )
            return resp.choices[0].message.content or ""
        r = requests.post(
            self._ollama_url,
            json={"model": self.ollama_model, "messages": messages, "stream": False},
            timeout=60,
        )
        r.raise_for_status()
        return r.json().get("message", {}).get("content", "") or ""

    def run_structured(
        self,
        messages: List[Dict[str, str]],
        schema: type[BaseModel] | None = None,
        *,
        temperature: float = 0.2,
        attempts: int = 3,
    ):
        prompt_messages = list(messages)
        last_exc: Exception | None = None
        for _ in range(attempts):
            raw = self.chat_json(prompt_messages, temperature=temperature)
            try:
                data = json.loads(raw)
                if schema:
                    return schema.model_validate(data)
                return data
            except (json.JSONDecodeError, ValidationError) as e:
                last_exc = e
                prompt_messages.append({
                    "role": "system",
                    "content": f"Your last output was invalid: {e}. Return ONLY JSON."
                })
        raise ChatError(f"Could not get valid structured output. Last error: {last_exc}")
