#!/bin/bash
# Mac/Linux script to set up and run the Flask application

echo "==================================="
echo "Landslide Simulator Flask Setup"
echo "==================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3 from https://www.python.org/"
    exit 1
fi

echo "[1/5] Python found, checking dependencies..."
python3 --version

echo "[2/5] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

echo "[3/5] Activating virtual environment and installing dependencies..."
source venv/bin/activate
pip install -r requirements.txt

echo "[4/5] Initializing database..."
python3 init_db.py

echo "[5/5] Starting Flask application..."
echo ""
echo "==================================="
echo "Flask app is running!"
echo "Visit: http://localhost:5000"
echo "==================================="
echo ""

python3 app.py
