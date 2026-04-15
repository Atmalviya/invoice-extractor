import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    llm_provider: str
    anthropic_api_key: str
    openai_api_key: str
    llm_model: str
    max_vision_pages: int
    text_sufficiency_threshold: int
    langextract_model_id: str


def get_settings() -> Settings:
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()

    if provider == "anthropic":
        default_model = "claude-sonnet-4-20250514"
    else:
        default_model = "gpt-4o"

    return Settings(
        llm_provider=provider,
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        llm_model=os.getenv("LLM_MODEL", default_model),
        max_vision_pages=int(os.getenv("MAX_VISION_PAGES", "10")),
        text_sufficiency_threshold=int(os.getenv("TEXT_SUFFICIENCY_THRESHOLD", "100")),
        langextract_model_id=os.getenv("LANGEXTRACT_MODEL_ID", "gpt-4o-mini"),
    )
