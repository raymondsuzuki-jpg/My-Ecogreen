"""Configuration values for EcoGreen."""

import os
from datetime import timedelta


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Set SECRET_KEY in the environment before deploying publicly.
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "local-development-key-change-before-deployment",
    )
    DATABASE = os.environ.get(
        "ECOGREEN_DATABASE",
        os.path.join(BASE_DIR, "instance", "ecogreen.sqlite3"),
    )
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads", "community")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
