import os
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///sms.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=60)
    CORS_ORIGIN = os.getenv("CORS_ORIGIN", "http://localhost:5173")


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-secret-key-with-at-least-thirty-two-characters"
    JWT_SECRET_KEY = "test-jwt-secret-key-with-at-least-thirty-two-characters"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    CORS_ORIGIN = "http://localhost:5173"
