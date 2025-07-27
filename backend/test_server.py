#!/usr/bin/env python3
"""
Simple test script to run the FastAPI server locally
"""

import uvicorn
from app.api.main import app

if __name__ == "__main__":
    print("🚀 Starting Personalized Learning Platform Backend...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation at: http://localhost:8000/docs")
    print("🔍 Health check at: http://localhost:8000/health")
    print("")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    uvicorn.run(
        "app.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 