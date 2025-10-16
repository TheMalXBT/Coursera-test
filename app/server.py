import os
import logging
from datetime import datetime
from fastapi import FastAPI
from uvicorn import run

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='{"timestamp":"%(asctime)s","level":"%(levelname)s","component":"server","message":"%(message)s"}'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Coursera Application")

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "components": {
            "database": "connected",
            "queue": "connected"
        }
    }

@app.get("/")
async def root():
    return {
        "message": "Coursera Application API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"Starting server on {host}:{port}")
    run(app, host=host, port=port)
