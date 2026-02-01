@echo off
REM Setup script for Enterprise Entity Extraction for Purview
REM Windows version
REM Run: setup.bat

setlocal enabledelayedexpansion

echo ==================================
echo Enterprise Entity Extraction Setup
echo Windows Version
echo ==================================

REM Check Python version
echo.
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% found

REM Create virtual environment
echo.
echo Creating virtual environment...
if exist "venv" (
    echo Virtual environment already exists
) else (
    python -m venv venv
    echo [OK] Virtual environment created
)

REM Activate virtual environment
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo [OK] Virtual environment activated

REM Upgrade pip
echo.
echo Upgrading pip, setuptools, and wheel...
python -m pip install --upgrade pip setuptools wheel
echo [OK] pip, setuptools, and wheel upgraded

REM Install dependencies
echo.
echo Installing required packages from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] All dependencies installed

REM Verify installation
echo.
echo Verifying installations...

python -c "import PyPDF2; print('[OK] PyPDF2 installed')"
python -c "from docx import Document; print('[OK] python-docx installed')"
python -c "import openpyxl; print('[OK] openpyxl installed')"
python -c "import requests; print('[OK] requests installed')"
python -c "from azure.identity import DefaultAzureCredential; print('[OK] azure-identity installed')"

echo.
echo ==================================
echo Setup Complete!
echo ==================================
echo.
echo Virtual environment is ACTIVATED
echo.
echo To run the examples, use:
echo   python example_scenarios.py
echo.
echo To deactivate later, run:
echo   deactivate
echo.
pause
