
# Hematology AI Streamlit Application - Demo Setup

## Quick Start

### Option 1: Automated Launch (Recommended)
```bash
# Linux/macOS
chmod +x launch_streamlit.sh
./launch_streamlit.sh

# Windows
launch_streamlit.bat
```

### Option 2: Manual Launch
```bash
# Install dependencies
pip install -r streamlit_requirements.txt
pip install "monai[all]>=1.3.0" "torch>=2.0.0" "torchvision>=0.15.0"

# Launch application
streamlit run streamlit_app.py
```

### Option 3: Demo Mode (Without MONAI)
```bash
# Install basic dependencies only
pip install streamlit plotly pandas pillow

# Launch in demo mode
streamlit run streamlit_app.py -- --demo-mode
```

## Access Application
1. Open web browser
2. Navigate to: http://localhost:8501
3. Upload sample images from: sample_images/
4. Explore all features!

## Features Available
- ✅ Image Upload & Display
- ✅ Mock Classification Results
- ✅ Confidence Scoring
- ✅ Analysis History
- ✅ Training Dataset Management
- ⚠️ Real AI Analysis (requires MONAI installation)

## Sample Images Included
- normal_cell.jpg: Normal mononuclear cell
- lymphoblast.jpg: Lymphoblast (blast cell)
- myeloblast.jpg: Myeloblast (myeloid blast)
- promyelocyte.jpg: Promyelocyte (APL-related)
- apl_cell.jpg: APL detection example

## Troubleshooting
- If MONAI import fails: Install with `pip install "monai[all]>=1.3.0"`
- If PyTorch fails: Install with `pip install torch torchvision`
- Port 8501 busy: Change port in launch script or config
- Memory issues: Close other applications, restart

## Next Steps
1. Test all features with sample images
2. Install MONAI for real AI analysis
3. Upload your own blood smear images
4. Build training dataset
5. Deploy in laboratory environment

---
Demo setup complete! Happy analyzing! 🩸
