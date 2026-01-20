import os

BASE_URL = os.environ.get("PUBLIC_BASE_URL", "")
PORT = int(os.environ.get("PORT","8000"))
HOST = os.environ.get("HOST")
TRANSPORT = os.environ.get("TRANSPORT")