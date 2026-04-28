#!/bin/bash

echo "Installing LINE Chatbot dependencies..."
pip install -r requirements.txt

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Copy .env.example to .env"
echo "2. Edit .env and add your API keys and LINE credentials"
echo "3. Run: python app.py"
echo ""
