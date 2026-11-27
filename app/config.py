from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str | None
    openrouter_base: str
    openrouter_model: str
    max_tool_steps: int

    @property
    def llm_enabled(self) -> bool:
        return bool(self.openrouter_api_key)


def get_settings() -> Settings:
    return Settings(
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY"),
        openrouter_base=os.getenv("OPENROUTER_BASE", "https://openrouter.ai/api/v1"),
        openrouter_model=os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat"),
        max_tool_steps=int(os.getenv("MAX_TOOL_STEPS", "4")),
    )


settings = get_settings()
