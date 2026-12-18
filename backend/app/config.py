from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    app_env: str = "development"
    frontend_origin: str = "http://localhost:5173"
    jwt_secret: str

    class Config:
        env_file = ".env"


settings = Settings()