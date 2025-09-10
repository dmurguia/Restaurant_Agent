#!/usr/bin/env python3
"""
Restaurant Agent AI - Dual Frontend Starter
Runs both Streamlit and Loveable frontends simultaneously
"""

import subprocess
import sys
import os
import time
import threading
from pathlib import Path

def start_streamlit():
    """Start the Streamlit frontend"""
    app_path = Path(__file__).parent / "app" / "frontend" / "streamlit_app.py"
    
    if not app_path.exists():
        print(f"Error: Streamlit app not found at {app_path}")
        return
    
    print("Starting Streamlit frontend on http://localhost:8501")
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", str(app_path),
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error starting Streamlit: {e}")

def start_loveable():
    """Start the Loveable React frontend"""
    frontend_path = Path(__file__).parent / "app" / "frontend" / "loveable"
    
    if not frontend_path.exists():
        print(f"Error: Loveable frontend not found at {frontend_path}")
        return
    
    # Check if node_modules exists, if not install dependencies
    if not (frontend_path / "node_modules").exists():
        print("Installing Loveable dependencies...")
        try:
            # Use shell=True for Windows npm compatibility
            subprocess.run("npm install", cwd=frontend_path, shell=True, check=True)
            print("Loveable dependencies installed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"Error installing Loveable dependencies: {e}")
            return
        except FileNotFoundError:
            print("Error: npm not found. Please install Node.js and npm first.")
            return
    
    print("Starting Loveable frontend on http://localhost:8080")
    try:
        # Use shell=True for Windows npm compatibility
        subprocess.run("npm run dev", cwd=frontend_path, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error starting Loveable frontend: {e}")

def main():
    """Start both frontends"""
    print("🚀 Starting Restaurant Agent AI with Dual Frontends...")
    print("=" * 60)
    print("📱 Streamlit Frontend: http://localhost:8501")
    print("🎨 Loveable Frontend:  http://localhost:8080")
    print("🔧 Backend API:        http://localhost:8000")
    print("=" * 60)
    
    # Start both frontends in separate threads
    streamlit_thread = threading.Thread(target=start_streamlit, daemon=True)
    loveable_thread = threading.Thread(target=start_loveable, daemon=True)
    
    streamlit_thread.start()
    time.sleep(2)  # Give Streamlit a moment to start
    loveable_thread.start()
    
    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping both frontends...")
        print("Frontends stopped by user")

if __name__ == "__main__":
    main()
