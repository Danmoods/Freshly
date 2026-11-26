import os


class Config:

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///juice_merchant.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    TESTING = False

    MAX_CONTENT_LENGTH = 1024 * 1024


class TestingConfig(Config):

    TESTING = True

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"