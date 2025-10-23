#!/usr/bin/env python3
"""
Simple run script for CreatorPulse MVP
"""

import subprocess
import sys
import os

def main():
    """Run CreatorPulse MVP"""
    print("🚀 Starting CreatorPulse MVP...")
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("Please copy env_example.txt to .env and configure your API keys")
        sys.exit(1)
    
    # Run Streamlit
    try:
        subprocess.run([
            "streamlit", "run", "app.py",
            "--server.port=8501",
            "--server.address=0.0.0.0",
            "--server.headless=true"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 CreatorPulse stopped")
        sys.exit(0)

if __name__ == "__main__":
    main()

