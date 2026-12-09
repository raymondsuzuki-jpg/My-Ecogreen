"""Configuration values for EcoGreen."""

import os


class Config:
    # This fallback is for local development only. Set SECRET_KEY in the
    # environment before deploying the application publicly.
    SECRET_KEY = os.environ.get("SECRET_KEY", "local-development-key-change-before-deployment")
