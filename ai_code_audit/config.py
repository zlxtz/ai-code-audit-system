import os
from dataclasses import dataclass

@dataclass
class AppConfig:
    max_file_size_kb: int = 512
    ai_api_key: str | None = None
    ai_base_url: str = "https://api.example.com/v1"
    ai_model: str = "your-model-name"
    ai_timeout_seconds: int = 30

def load_config() -> AppConfig:
    return AppConfig(
        max_file_size_kb=int(os.getenv("AI_AUDIT_MAX_FILE_SIZE_KB", "512")),
        ai_api_key=os.getenv("AI_AUDIT_API_KEY"),
        ai_base_url=os.getenv("AI_AUDIT_BASE_URL", "https://api.example.com/v1"),
        ai_model=os.getenv("AI_AUDIT_MODEL", "your-model-name"),
        ai_timeout_seconds=int(os.getenv("AI_AUDIT_TIMEOUT_SECONDS", "30")),
    )
