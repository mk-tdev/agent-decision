#!/usr/bin/env python
"""
Convenience script to run the FastAPI application
"""
import uvicorn
from app.config import settings

if __name__ == "__main__":
    print("Starting Agent Decision Backend...")
    print(f"Server: http://{settings.host}:{settings.port}")
    print(f"Docs: http://{settings.host}:{settings.port}/docs")
    print(f"Using reasoning model: {settings.reasoning_model}")
    print(f"Using agent model: {settings.agent_model}")

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
