from pydantic_settings import BaseSettings, SettingsConfigDict

class settings(BaseSettings):
    app_name: str =  "JDForgeAI"
    database_url: str = ""
    JWT_SECRET_KEY:str
    JWT_ALGORITHM:str
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int=60
    AUTH_ENABLED: bool = True
    GROQ_API_KEY: str
    LLM_PROVIDER:str = "groq"
    LLM_MODEL:str = "openai/gpt-oss-120b"
    TAVILY_API_KEY: str

    model_config = SettingsConfigDict(env_file = ".env")

settings = settings()
