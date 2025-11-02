#!/usr/bin/env python3
"""
Demo script for testing the Hematology AI Streamlit application
This script creates sample data and tests the application functionality
"""

import os
import sys
import json

# Add current directory to path for imports
sys.path.append(os.path.dirname(__file__))

def create_sample_images():
    """Create sample blood smear images for testing"""
    print("🩸 Creating sample blood smear images...")
    
    # Create sample directory
    sample_dir = "sample_images"
    os.makedirs(sample_dir, exist_ok=True)
    
    # Create different types of sample images
    image_types = [
        ("normal_cell.jpg", "Normal Mononuclear Cell"),
        ("lymphoblast.jpg", "Lymphoblast"),
        ("myeloblast.jpg", "Myeloblast"),
        ("promyelocyte.jpg", "Promyelocyte"),
        ("apl_cell.jpg", "APL (Abnormal)")
    ]
    
    try:
        from PIL import Image, ImageDraw
        import numpy as np
        
        for filename, description in image_types:
            # Create a simple colored circle to represent a cell
            img = Image.new('RGB', (400, 400), color='white')
            draw = ImageDraw.Draw(img)
            
            # Draw cell nucleus
            draw.ellipse([150, 150, 250, 250], fill='purple', outline='black', width=2)
            
            # Draw cytoplasm
            draw.ellipse([140, 140, 260, 260], fill='lightblue', outline='blue', width=1)
            
            # Add some texture/speckles for realism
            for _ in range(20):
                x = np.random.randint(160, 240)
                y = np.random.randint(160, 240)
                draw.ellipse([x-2, y-2, x+2, y+2], fill='darkblue')
            
            # Save image
            filepath = os.path.join(sample_dir, filename)
            img.save(filepath, 'JPEG', quality=95)
            print(f"  ✅ Created: {filename} - {description}")
        
        print(f"📁 Sample images saved to: {sample_dir}/")
        return sample_dir
        
    except ImportError:
        print("  ⚠️ Pillow not available - creating placeholder files")
        for filename, description in image_types:
            filepath = os.path.join(sample_dir, filename)
            with open(filepath, 'w') as f:
                f.write(f"# Placeholder for {description}\n# Upload a real blood smear image to test")
            print(f"  📝 Created placeholder: {filename} - {description}")
        return sample_dir

def create_sample_config():
    """Create sample configuration for testing"""
    print("⚙️ Creating sample configuration...")
    
    config = {
        "demo_mode": True,
        "model_loaded": False,
        "sample_data": {
            "total_analyses": 0,
            "apl_detections": 0,
            "high_confidence_results": 0
        },
        "class_mapping": {
            "0": "Normal Mononuclear Cell",
            "1": "Lymphoblast", 
            "2": "Myeloblast",
            "3": "Promyelocyte",
            "4": "Monoblast",
            "5": "Atypical Lymphocyte",
            "6": "Abnormal Monocyte",
            "7": "Myelocyte",
            "8": "Metamyelocyte",
            "9": "Band Form"
        }
    }
    
    with open('demo_config.json', 'w') as f:
        json.dump(config, f, indent=2)
    
    print("  ✅ Sample configuration created: demo_config.json")
    return config

def test_imports():
    """Test if all required imports work"""
    print("🔍 Testing imports...")
    
    # Test core dependencies (graceful failure)
    dependencies = [
        ("streamlit", "Streamlit"),
        ("plotly", "Plotly"),
        ("pandas", "Pandas"),
        ("PIL", "Pillow/PIL"),
        ("numpy", "NumPy"),
        ("torch", "PyTorch"),
        ("monai", "MONAI")
    ]
    
    available_deps = []
    missing_deps = []
    
    for module, name in dependencies:
        try:
            __import__(module)
            print(f"  ✅ {name}")
            available_deps.append(name)
        except ImportError as e:
            print(f"  ⚠️ {name}: Not installed (will be installed during launch)")
            missing_deps.append(name)
    
    print(f"\n📊 Import Summary:")
    print(f"  Available: {len(available_deps)}/{len(dependencies)}")
    print(f"  Missing: {len(missing_deps)}/{len(dependencies)}")
    
    if len(missing_deps) > 0:
        print(f"\n📦 Missing dependencies will be installed during launch:")
        for dep in missing_deps:
            print(f"    - {dep}")
    
    return len(available_deps) >= 3  # Return True if core dependencies available

def create_launch_instructions():
    """Create launch instructions for users"""
    print("📋 Creating launch instructions...")
    
    instructions = """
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
"""
    
    with open('DEMO_INSTRUCTIONS.md', 'w') as f:
        f.write(instructions)
    
    print("  ✅ Launch instructions saved: DEMO_INSTRUCTIONS.md")
    return instructions

def main():
    """Main demo setup function"""
    print("🩸 Hematology AI - Streamlit Demo Setup")
    print("=" * 50)
    
    # Test imports
    test_imports()
    
    # Create sample images
    sample_dir = create_sample_images()
    
    # Create sample configuration
    create_sample_config()
    
    # Create launch instructions
    create_launch_instructions()
    
    print("\n🎉 Demo setup complete!")
    print("\n📋 Next Steps:")
    print("1. Review DEMO_INSTRUCTIONS.md")
    print("2. Run: streamlit run streamlit_app.py")
    print("3. Open: http://localhost:8501")
    print("4. Test with sample images from: sample_images/")
    print("\n⚠️  Note: Full AI analysis requires MONAI installation")
    print("    Run launch_streamlit.sh or launch_streamlit.bat for complete setup")

if __name__ == "__main__":
    main()