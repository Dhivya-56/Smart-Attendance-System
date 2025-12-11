@echo off
echo ========================================
echo Smart Attendance System - Quick Start
echo ========================================
echo.

echo Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)
echo.

echo Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created successfully
) else (
    echo Virtual environment already exists
)
echo.

echo Activating virtual environment...
call venv\Scripts\activate
echo.

echo Installing dependencies...
pip install -r requirements.txt
echo.

echo Creating necessary directories...
if not exist "uploads\ears" mkdir "uploads\ears"
if not exist "static\images" mkdir "static\images"
echo.

echo ========================================
echo Setup complete!
echo ========================================
echo.
echo To start the application, run:
echo   python app.py
echo.
echo Then open your browser and navigate to:
echo   http://localhost:5000
echo.
echo Default admin credentials:
echo   Username: admin
echo   Password: admin123
echo.
echo ========================================
pause
