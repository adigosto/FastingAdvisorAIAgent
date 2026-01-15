# DEPRECATED: Use backend/main.py instead
#
# This file (backend/web/main.py) is an older version that uses JsonMemoryRepository.
# The main application now uses backend/main.py with SQLiteMemoryRepository and
# the refactored architecture (LearningAgent, MemoryService, DTOs).
#
# To run the server, use:
#   python -m backend.main
# or:
#   uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
#
# NOT:
#   uvicorn backend.web.main:app --reload --host 0.0.0.0 --port 8000

from fastapi import FastAPI

app = FastAPI(title="DEPRECATED - Use backend.main instead")

@app.get("/")
async def root():
    return {
        "error": "This endpoint is deprecated",
        "message": "Please use backend.main:app instead of backend.web.main:app",
        "correct_command": "uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000"
    }
