import os
import json
from dotenv import load_dotenv, find_dotenv

CONFIG_PATH = "config.json"

load_dotenv(find_dotenv(), override=True)


def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)


config = load_config()

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "standard")
LOG_FILE = os.getenv("LOG_FILE", None)

# OCI configuration
OCI_NAMESPACE = os.getenv("OCI_NAMESPACE", None)
OCI_BUCKET_NAME = os.getenv("OCI_BUCKET_NAME", None)

# Auth secrets — must come from environment, never from a tracked file.
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET environment variable is required. "
        "Set it in .env (local) or via secrets.DOTENV_CONTENTS (deployed)."
    )

_valid_users_raw = os.getenv("VALID_USERS_JSON")
if not _valid_users_raw:
    raise RuntimeError(
        "VALID_USERS_JSON environment variable is required. "
        'Format: {"username": "<pbkdf2-werkzeug-hash>", ...}'
    )
try:
    VALID_USERS = json.loads(_valid_users_raw)
except json.JSONDecodeError as e:
    raise RuntimeError(f"VALID_USERS_JSON is not valid JSON: {e}") from e

# Expose for legacy access via the config dict
config["valid_users"] = VALID_USERS
