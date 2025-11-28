from .config import *
from .private import *
from .networks import *


def check_env_vars(env_vars):
    missing_vars = [var for var in env_vars if not os.environ.get(var)]
    if missing_vars:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing_vars)}"
        )


required_env_vars = [
    "GPT_API_KEY",
    "DB_HOST",
    "DB_PORT",
    "DB_USER",
    "DB_PASSWORD",
    "DB_NAME",
    "GOOGLE_CLIENT_ID",
    "GOOGLE_CLIENT_SECRET",
    "BACKEND_URL"
]

# Check for missing environment variables
check_env_vars(required_env_vars)
