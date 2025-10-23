#!/usr/bin/env python3
"""
CreatorPulse MVP Startup Script
Run this script to start the CreatorPulse application
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all required packages are installed"""
    try:
        import streamlit
        import supabase
        import openai
        import resend
        import firecrawl
        import pandas
        import numpy
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists and has required variables"""
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found")
        print("Please copy env_example.txt to .env and fill in your API keys")
        return False
    
    required_vars = [
        "SUPABASE_URL",
        "SUPABASE_KEY", 
        "RESEND_API_KEY",
        "FIRECRAWL_API_KEY",
        "OPENAI_API_KEY"
    ]
    
    missing_vars = []
    with open(env_file) as f:
        content = f.read()
        for var in required_vars:
            if f"{var}=your_" in content or f"{var}=" not in content:
                missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing or incomplete environment variables: {', '.join(missing_vars)}")
        print("Please update your .env file with valid API keys")
        return False
    
    print("✅ Environment variables configured")
    return True

def main():
    """Main startup function"""
    print("🚀 Starting CreatorPulse MVP...")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check environment
    if not check_env_file():
        sys.exit(1)
    
    print("=" * 50)
    print("✅ All checks passed!")
    print("🌐 Starting Streamlit application...")
    print("📱 Open your browser to http://localhost:8501")
    print("=" * 50)
    
    # Start Streamlit
    try:
        subprocess.run(["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting Streamlit: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 CreatorPulse stopped by user")
        sys.exit(0)

if __name__ == "__main__":
    main()
