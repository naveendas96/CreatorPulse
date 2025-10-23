@echo off
echo Starting CreatorPulse MVP...
echo.

REM Check if .env file exists
if not exist .env (
    echo ERROR: .env file not found!
    echo Please copy env_example.txt to .env and configure your API keys
    pause
    exit /b 1
)

REM Run Streamlit
streamlit run app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true

pause

