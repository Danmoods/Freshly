import os
import re

from pathlib import Path
from dotenv import load_dotenv


# Locate and load the backend environment file

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


# Base configuration

class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = (
        os.getenv("DATABASE_URL")
        or "sqlite:///juice_merchant.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    TESTING = False

    DEBUG = False

    MAX_CONTENT_LENGTH = 1024 * 1024

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]


# Development configuration

class DevelopmentConfig(Config):

    DEBUG = True


# Testing configuration

class TestingConfig(Config):

    TESTING = True

    DEBUG = False

    SECRET_KEY = "testing-only-secret-key"

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


# Production configuration

class ProductionConfig(Config):

    DEBUG = False

    TESTING = False

    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", ""
        ).split(",")
        if origin.strip()
    ]


# Select configuration

def get_config():

    environment = os.getenv(
        "APP_ENV", "development"
    ).strip().lower()

    configurations = {

        "development": DevelopmentConfig,

        "testing": TestingConfig,

        "production": ProductionConfig

    }

    if environment not in configurations:

        raise RuntimeError(
            f"Unknown application environment: {environment}"
        )

    selected_config = configurations[environment]

    if environment == "production":

        if not re.fullmatch(
            r"[0-9a-fA-F]{64}",
            selected_config.SECRET_KEY or ""
        ):

            raise RuntimeError(
                "A valid production SECRET_KEY is required."
            )

        if not selected_config.SQLALCHEMY_DATABASE_URI:

            raise RuntimeError(
                "Production DATABASE_URL is required."
            )

        if (
            not selected_config.CORS_ORIGINS
            or "*" in selected_config.CORS_ORIGINS
        ):

            raise RuntimeError(
                "Explicit production CORS_ORIGINS are required."
            )

    return selected_config