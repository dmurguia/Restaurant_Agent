#!/usr/bin/env python3
"""
Restaurant Agent AI - Frontend Starter
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Start the Streamlit frontend"""
    
    # Get the path to the Streamlit app
    app_path = Path(__file__).parent / "app" / "frontend" / "streamlit_app.py"
    
    if not app_path.exists():
        print(f"Error: Streamlit app not found at {app_path}")
        sys.exit(1)
    
    print("Starting Restaurant Agent AI Frontend...")
    print(f"App path: {app_path}")
    
    # Start Streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", str(app_path),
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ], check=True)
    except KeyboardInterrupt:
        print("\nFrontend stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"Error starting frontend: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
