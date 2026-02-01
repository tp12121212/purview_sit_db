#!/bin/bash
# Setup script for Enterprise Entity Extraction for Purview
# Linux/macOS version
# Run: bash setup.sh

set -e  # Exit on any error

echo "=================================="
echo "Enterprise Entity Extraction Setup"
echo "Linux/macOS Version"
echo "=================================="

# Check Python version
echo ""
echo "Checking Python installation..."
if ! command -v python3.11 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✓ Python $PYTHON_VERSION found"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists"
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
echo ""
echo "Upgrading pip, setuptools, and wheel..."
pip install --upgrade pip setuptools wheel
echo "✓ pip, setuptools, and wheel upgraded"

# Install dependencies
echo ""
echo "Installing required packages from requirements.txt..."
pip install -r requirements.txt
echo "✓ All dependencies installed"

# Verify installation
echo ""
echo "Verifying installations..."
python3 -c "import PyPDF2; print('✓ PyPDF2 installed')"
python3 -c "from docx import Document; print('✓ python-docx installed')"
python3 -c "import openpyxl; print('✓ openpyxl installed')"
python3 -c "import requests; print('✓ requests installed')"
python3 -c "from azure.identity import DefaultAzureCredential; print('✓ azure-identity installed')"

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "To activate the virtual environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run the examples, use:"
echo "  python example_scenarios.py"
echo ""
echo "To deactivate later, run:"
echo "  deactivate"
echo ""
