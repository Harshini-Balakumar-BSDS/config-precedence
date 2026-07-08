from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import yaml
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()

config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}

# Load config.development.yaml
with open("config.development.yaml", "r") as file:
    yaml_config = yaml.safe_load(file)

# Override defaults with YAML values
config.update(yaml_config)

def to_bool(value):
    return str(value).lower() in ["true", "1", "yes", "on"]

# Read APP_DEBUG from .env
if os.getenv("APP_DEBUG") is not None:
    config["debug"] = to_bool(os.getenv("APP_DEBUG"))

# Read NUM_WORKERS from .env (special requirement)
if os.getenv("NUM_WORKERS") is not None:
    config["workers"] = int(os.getenv("NUM_WORKERS"))

# APP_PORT
if os.getenv("APP_PORT") is not None:
    config["port"] = int(os.getenv("APP_PORT"))

# APP_WORKERS
if os.getenv("APP_WORKERS") is not None:
    config["workers"] = int(os.getenv("APP_WORKERS"))

# APP_DEBUG
if os.getenv("APP_DEBUG") is not None:
    config["debug"] = to_bool(os.getenv("APP_DEBUG"))

# APP_LOG_LEVEL
if os.getenv("APP_LOG_LEVEL") is not None:
    config["log_level"] = os.getenv("APP_LOG_LEVEL")

# APP_API_KEY
if os.getenv("APP_API_KEY") is not None:
    config["api_key"] = os.getenv("APP_API_KEY")

@app.get("/effective-config")
def effective_config(request: Request):

    # Make a copy so the original config isn't modified
    final_config = config.copy()

    # Read query parameters (highest priority)
    query = request.query_params

    if "port" in query:
    final_config["port"] = int(query["port"])

    if "workers" in query:
        final_config["workers"] = int(query["workers"])

    if "debug" in query:
        final_config["debug"] = to_bool(query["debug"])

    if "log_level" in query:
        
        final_config["log_level"] = query["log_level"]

if "api_key" in query:
    final_config["api_key"] = query["api_key"]
    if "set-log_level" in query:
        final_config["log_level"] = query["set-log_level"]

    if "set-api_key" in query:
        final_config["api_key"] = query["set-api_key"]

    # Never expose the real API key
    final_config["api_key"] = "****"

    return final_config

@app.get("/")
def home():
    return {
        "message": "Configuration API is running"
    }

