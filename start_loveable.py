#!/usr/bin/env python3
"""
Restaurant Agent AI - Loveable Frontend Starter
"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    """Start the Loveable React frontend"""
    
    # Get the path to the Loveable frontend
    frontend_path = Path(__file__).parent / "app" / "frontend" / "loveable"
    
    if not frontend_path.exists():
        print(f"Error: Loveable frontend not found at {frontend_path}")
        sys.exit(1)
    
    print("Starting Restaurant Agent AI Loveable Frontend...")
    print(f"Frontend path: {frontend_path}")
    
    # Check if node_modules exists, if not install dependencies
    if not (frontend_path / "node_modules").exists():
        print("Installing dependencies...")
        try:
            # Use shell=True for Windows npm compatibility
            subprocess.run("npm install", cwd=frontend_path, shell=True, check=True)
            print("Dependencies installed successfully!")
        except subprocess.CalledProcessError as e:
            print(f"Error installing dependencies: {e}")
            sys.exit(1)
        except FileNotFoundError:
            print("Error: npm not found. Please install Node.js and npm first.")
            sys.exit(1)
    
    # Start the development server
    try:
        print("Starting development server on http://localhost:8080")
        # Use shell=True for Windows npm compatibility
        subprocess.run("npm run dev", cwd=frontend_path, shell=True, check=True)
    except KeyboardInterrupt:
        print("\nLoveable frontend stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"Error starting frontend: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
