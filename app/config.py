import os
from typing import Optional


class Config:
    """Base configuration for the application.

    Reads the database URL from OBRAS_DATABASE_URL. Fails fast if missing
    (except when running tests using TestConfig).
    """

    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret")
    SQLALCHEMY_DATABASE_URI: Optional[str] = os.getenv("OBRAS_DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    # Optional global access code; when set, all routes (except /health) require it
    ACCESS_CODE: Optional[str] = os.getenv("OBRAS_ACCESS_CODE")

    def validate(self) -> None:
        if not self.SQLALCHEMY_DATABASE_URI:
            raise RuntimeError(
                "OBRAS_DATABASE_URL não definida. Configure a variável de ambiente."
            )


class DevConfig(Config):
    DEBUG: bool = True


class ProdConfig(Config):
    DEBUG: bool = False


class TestConfig(Config):
    TESTING: bool = True
    # Use in-memory SQLite for tests while keeping compatibility
    SQLALCHEMY_DATABASE_URI: str = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")

    def validate(self) -> None:  # type: ignore[override]
        # Allow tests without OBRAS_DATABASE_URL
        pass


def get_config_from_env() -> Config:
    env = os.getenv("FLASK_ENV", "development").lower()
    if env in ("production", "prod"):
        cfg = ProdConfig()
    elif env in ("testing", "test"):
        cfg = TestConfig()
    else:
        cfg = DevConfig()

    # Only validate outside tests
    if not isinstance(cfg, TestConfig):
        cfg.validate()
    return cfg
