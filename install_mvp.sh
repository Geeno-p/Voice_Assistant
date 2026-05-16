#!/bin/bash
# Quick MVP Installation Script

echo "🚀 Installing Voice AI Assistant MVP..."
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed"
else
    echo "❌ Installation failed"
    exit 1
fi

echo ""
echo "🔑 Setting up API key..."

# Check if .env exists
if [ ! -f .env ]; then
    cp .env.template .env
    echo "📝 Created .env file from template"
    echo "⚠️  Please edit .env and add your GEMINI_API_KEY"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "🧪 Testing components..."
python3 test_mvp.py

echo ""
echo "=" * 50
echo "🎉 Installation complete!"
echo "=" * 50
echo ""
echo "Next steps:"
echo "1. Edit .env and add your GEMINI_API_KEY"
echo "2. Run: python3 run_mvp.py"
echo "3. Open: http://localhost:8501"
echo ""
echo "✨ Ready to demo!"
