#!/bin/bash

echo "🚀 Deploying Horcrux Hunt CTF Platform..."

# Create directory structure
mkdir -p horcrux-hunt-ctf/{templates,static/{css,images,uploads},challenges}
cd horcrux-hunt-ctf

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python init_db.py

# Run the application
python app.py