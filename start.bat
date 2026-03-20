@echo off
REM Windows batch script to set up and run the Flask application

echo ===================================
echo Landslide Simulator Flask Setup
echo ===================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    exit /b 1
)

echo [1/5] Python found, checking dependencies...
pip --version >nul 2>&1

echo [2/5] Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)

echo [3/5] Activating virtual environment and installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt

echo [4/5] Initializing database...
python init_db.py

echo [5/5] Starting Flask application...
echo.
echo ===================================
echo Flask app is running!
echo Visit: http://localhost:5000
echo ===================================
echo.

python app.py

pause
