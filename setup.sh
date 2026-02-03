#!/bin/bash

# Setup script for Modern Grocy

echo "=== Modern Grocy Setup ==="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please edit .env file with your configuration"
else
    echo ".env file already exists"
fi

# Check if config.py exists
if [ ! -f config.py ]; then
    echo "Creating config.py from config.example.py..."
    cp config.example.py config.py
    echo "Please edit config.py with your Grocy instance details"
else
    echo "config.py already exists"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Edit config.py with your Grocy API details"
echo "3. Run: docker-compose up -d"
echo "4. Access Grocy at http://localhost:9283"
echo "5. Access Modern Grocy at http://localhost:5000"
echo ""
echo "To get your Grocy API key:"
echo "1. Open Grocy at http://localhost:9283"
echo "2. Go to Settings -> API Keys"
echo "3. Generate a new API key"
echo "4. Update GROCY_API_KEY in .env file"
