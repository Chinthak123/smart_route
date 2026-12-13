import importlib.util
import os
import sys
from fastapi import FastAPI

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND = os.path.join(ROOT, "backend")
if BACKEND not in sys.path:
    sys.path.insert(0, BACKEND)

spec = importlib.util.spec_from_file_location(
    "smartroute_backend_api", os.path.join(BACKEND, "api.py")
)
backend_api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backend_api)

app = FastAPI()
app.mount("/api", backend_api.app)
