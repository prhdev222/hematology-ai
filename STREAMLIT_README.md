# Hematology AI Streamlit Web Application

## Overview

This Streamlit web application provides a user-friendly interface for laboratory personnel to upload peripheral blood smear images for AI-powered hematological analysis using the MONAI framework.

## Features

### 🔬 Core Functionality
- **Image Upload & Analysis**: Upload multiple blood smear images for batch processing
- **AI Classification**: 5-step MONAI-powered classification pipeline
- **APL Emergency Detection**: Automatic detection of Acute Promyelocytic Leukemia
- **Confidence Scoring**: Real-time confidence indicators for result reliability
- **Clinical Decision Support**: AI-generated recommendations for clinical action

### 📊 Training & Dataset Management
- **Training Dataset Builder**: Collect images for model fine-tuning
- **Dataset Export**: Export training data in proper MONAI format
- **Analysis History**: Track and review all previous analyses
- **Performance Metrics**: View classification statistics and trends

### 🏥 Clinical Features
- **Hierarchical Classification**: WBC detection → Nuclear morphology → Mononuclear classification → Blast classification → APL detection
- **Multiple Model Support**: DenseNet121 and EfficientNet architectures
- **Medical Interpretability**: Grad-CAM visualization for model transparency
- **Emergency Protocols**: Automated APL alerts with treatment recommendations

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- 4GB+ RAM (8GB recommended)
- Modern web browser
- Laboratory network access (for multi-user deployment)

### Quick Installation

#### For Linux/macOS:
```bash
chmod +x launch_streamlit.sh
./launch_streamlit.sh
```

#### For Windows:
```batch
launch_streamlit.bat
```

### Manual Installation

1. **Create Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # OR
   venv\Scripts\activate.bat  # Windows
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r streamlit_requirements.txt
   pip install "monai[all]>=1.3.0" "torch>=2.0.0" "torchvision>=0.15.0"
   ```

3. **Launch Application**:
   ```bash
   streamlit run streamlit_app.py
   ```

4. **Access Application**:
   - Open web browser to `http://localhost:8501`
   - For network access: `http://your-server-ip:8501`

## User Guide

### 1. Upload & Analyze Images

1. **Navigate to "Upload & Analyze"** section
2. **Upload Images**: Select one or more blood smear images (JPG, PNG, JPEG)
3. **Analyze**: Click "Analyze Image" for each uploaded image
4. **Review Results**: 
   - Classification result with confidence score
   - Step-by-step pipeline analysis
   - Probability distribution chart
   - Clinical recommendations

### 2. Build Training Dataset

1. **Navigate to "Training Dataset"** section
2. **Select Training Images**: Check "Add to training dataset" when uploading
3. **Manage Dataset**: View, export, or clear training data
4. **Fine-tune Model**: Use collected data for model improvement

### 3. Monitor Analysis History

1. **Navigate to "Analysis History"** section
2. **View Results**: Review all previous analyses
3. **Statistics**: Monitor confidence levels and APL detection rates
4. **Export Data**: Download analysis reports

### 4. Model Information

- **Architecture Details**: View current model specifications
- **Classification Classes**: See all supported cell types
- **Pipeline Steps**: Understand the 5-step classification process

## Clinical Integration

### Classification Results

The application provides comprehensive analysis including:

- **Primary Classification**: Main cell type identification
- **Confidence Level**: Reliability indicator (High ≥95%, Medium 80-95%, Low <80%)
- **Step-by-Step Analysis**: Detailed pipeline breakdown
- **Emergency Detection**: APL alerts with immediate treatment protocols

### Cell Type Classifications

1. **Normal Mononuclear Cells** (Class 0)
2. **Lymphoblast** (Class 1)
3. **Myeloblast** (Class 2)
4. **Promyelocyte** (Class 3)
5. **Monoblast** (Class 4)
6. **Atypical Lymphocyte** (Class 5)
7. **Abnormal Monocyte** (Class 6)
8. **Myelocyte** (Class 7)
9. **Metamyelocyte** (Class 8)
10. **Band Form** (Class 9)

### Emergency Protocols

#### APL (Acute Promyelocytic Leukemia) Detection
- **Alert Level**: CRITICAL
- **Action**: Immediate ATRA/ATO treatment protocol
- **Notification**: Alert hematologist on call
- **Confidence Threshold**: 95% (configurable)

#### Blast Cell Detection
- **Alert Level**: HIGH PRIORITY
- **Action**: Consider acute leukemia workup
- **Recommendation**: Bone marrow aspiration if clinically indicated
- **Follow-up**: Hematology consultation

## Technical Specifications

### System Requirements
- **Memory**: 4GB minimum, 8GB recommended
- **Storage**: 2GB for application + training data
- **Network**: Internet connection for initial setup
- **Browser**: Chrome, Firefox, Safari, Edge (latest versions)

### Performance
- **Image Processing**: ~2-5 seconds per image
- **Batch Processing**: Supports up to 20 images simultaneously
- **Model Loading**: ~10-15 seconds on first use
- **Concurrent Users**: Supports multiple laboratory users

### Security & Privacy
- **Local Processing**: All analysis performed locally
- **No Data Transmission**: Images stay within laboratory network
- **User Authentication**: Configurable for hospital systems
- **Audit Trail**: Complete analysis logging

## Troubleshooting

### Common Issues

1. **Model Loading Errors**:
   - Verify all MONAI dependencies are installed
   - Check Python version (3.8+ required)
   - Ensure sufficient memory (4GB+)

2. **Image Upload Problems**:
   - Check file format (JPG, PNG, JPEG only)
   - Verify image file size (<10MB recommended)
   - Ensure proper network permissions

3. **Slow Performance**:
   - Close unnecessary browser tabs
   - Check available system memory
   - Restart application if needed

4. **Classification Errors**:
   - Verify blood smear image quality
   - Ensure proper staining and resolution
   - Check lighting and focus

### Support

For technical support:
1. Check troubleshooting section above
2. Review application logs in `logs/` directory
3. Verify MONAI installation: `pip list | grep monai`
4. Test with sample images provided

## Deployment Considerations

### Laboratory Network Setup
- Configure firewall rules for port 8501
- Set up user authentication if required
- Enable HTTPS for secure communication
- Configure backup procedures for analysis data

### Multi-User Environment
- Use reverse proxy (nginx, Apache) for load balancing
- Configure session persistence
- Set up user access controls
- Monitor resource usage

### Data Management
- Regular backup of analysis history
- Secure storage of training datasets
- Compliance with laboratory data policies
- Archive old analyses periodically

## License & Disclaimer

**For Clinical Use Only**: This application is designed for laboratory use with qualified personnel. Always consult with board-certified hematologists for clinical decision-making.

**AI Limitations**: While this system provides advanced AI analysis, it is not a substitute for professional medical judgment. Use results as a diagnostic aid, not definitive diagnosis.

**Regulatory Compliance**: Ensure compliance with local medical device regulations and laboratory accreditation standards.

---

**Version**: 1.0  
**Last Updated**: 2025-11-01  
**Contact**: Laboratory IT Support