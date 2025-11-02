@echo off
REM Hematology AI Streamlit Application Launcher for Windows
REM For laboratory deployment

echo 🩸 Starting Hematology AI Streamlit Application...
echo ================================================

REM Check if virtual environment exists
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/upgrade pip
echo ⬆️ Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo 📦 Installing requirements...
if exist "streamlit_requirements.txt" (
    pip install -r streamlit_requirements.txt
) else (
    echo ❌ streamlit_requirements.txt not found!
    pause
    exit /b 1
)

REM Additional MONAI installation
echo 🔬 Setting up MONAI framework...
pip install "monai[all]>=1.3.0" "torch>=2.0.0" "torchvision>=0.15.0"

REM Create necessary directories
echo 📁 Creating directories...
if not exist "logs" mkdir logs
if not exist "uploads" mkdir uploads
if not exist "results" mkdir results

REM Set environment variables
set STREAMLIT_SERVER_PORT=8501
set STREAMLIT_SERVER_ADDRESS=0.0.0.0
set STREAMLIT_SERVER_HEADLESS=true
set STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

echo.
echo ✅ Setup complete!
echo 🌐 Starting Streamlit server on http://localhost:8501
echo.
echo 📋 Instructions:
echo    1. Open your web browser
echo    2. Navigate to http://localhost:8501
echo    3. Upload blood smear images for analysis
echo    4. Use 'Training Dataset' section to build training sets
echo.
echo ⚠️  Note: This is for laboratory use only.
echo    Always consult qualified hematologists for clinical decisions.
echo.

REM Launch Streamlit
streamlit run streamlit_app.py --server.port 8501 --server.address 0.0.0.0

pause