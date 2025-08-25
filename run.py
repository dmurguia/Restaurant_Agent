#!/usr/bin/env python3
"""
Restaurant Agent AI - Main Application Runner
"""

import uvicorn
import os
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent / "app"))

from app.main import app
from app.models.database import create_tables

def main():
    """Main application entry point"""
    
    # Create database tables
    print("Creating database tables...")
    create_tables()
    
    # Get configuration
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    print(f"Starting Restaurant Agent AI on {host}:{port}")
    print(f"Debug mode: {debug}")
    
    # Start the server
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )

if __name__ == "__main__":
    main()
