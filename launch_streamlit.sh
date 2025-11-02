#!/bin/bash

# Hematology AI Streamlit Application Launcher
# For laboratory deployment

echo "🩸 Starting Hematology AI Streamlit Application..."
echo "================================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install/upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📦 Installing requirements..."
if [ -f "streamlit_requirements.txt" ]; then
    pip install -r streamlit_requirements.txt
else
    echo "❌ streamlit_requirements.txt not found!"
    exit 1
fi

# Additional MONAI installation (if not already installed)
echo "🔬 Setting up MONAI framework..."
pip install "monai[all]>=1.3.0" "torch>=2.0.0" "torchvision>=0.15.0"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p logs
mkdir -p uploads
mkdir -p results

# Set environment variables
export STREAMLIT_SERVER_PORT=8501
export STREAMLIT_SERVER_ADDRESS=0.0.0.0
export STREAMLIT_SERVER_HEADLESS=true
export STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

echo ""
echo "✅ Setup complete!"
echo "🌐 Starting Streamlit server on http://localhost:8501"
echo ""
echo "📋 Instructions:"
echo "   1. Open your web browser"
echo "   2. Navigate to http://localhost:8501"
echo "   3. Upload blood smear images for analysis"
echo "   4. Use 'Training Dataset' section to build training sets"
echo ""
echo "⚠️  Note: This is for laboratory use only."
echo "   Always consult qualified hematologists for clinical decisions."
echo ""

# Launch Streamlit
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0