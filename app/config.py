from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    llm_base_url: str = "http://localhost:11434/v1"  # Ollama by default (free, local)
    llm_model: str = "qwen2.5:3b"
    llm_api_key: str = "ollama"
    whisper_model: str = "small"
    whisper_device: str = "cpu"  # "cuda" needs the CUDA 12 libraries installed
    piper_voice: str = "models/es_ES-davefx-medium.onnx"
    db_url: str = "sqlite:///data/app.db"


settings = Settings()
