from __future__ import annotations

from typing import Any, Dict

from openai import OpenAI

from ..config import AgentConfig


class AgentClient:
    def __init__(self, cfg: AgentConfig):
        self.cfg = cfg
        provider = self.cfg.model.get("provider", "openai")
        if provider != "openai":
            raise NotImplementedError(f"Provider {provider} not implemented in MVP")

        api_key = self.cfg.model.get("api_key")
        if not api_key:
            raise RuntimeError("OpenAI API key missing in agent.model.api_key")

        self.client = OpenAI(api_key=api_key)
        self.model_id = self.cfg.model["model_id"]

    def complete(self, prompt: str) -> str:
        """Complete a prompt using the configured model."""
        try:
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=self.cfg.max_tokens,
                temperature=self.cfg.temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            raise RuntimeError(f"Agent completion failed: {e}") from e

