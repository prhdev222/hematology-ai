---
title: Hematology AI - Blood Smear Analysis
emoji: 🩸
colorFrom: red
colorTo: blue
sdk: docker
sdk_version: latest
pinned: false
license: mit
---

# Hematology AI - Blood Smear Analysis

AI-powered hematological cell classification system using MONAI framework for clinical decision support.

## Features

- 🔬 **5-Step AI Pipeline**: WBC detection → Nuclear morphology → Mononuclear classification → Blast classification → APL detection
- 📸 **Image Upload & Analysis**: Upload peripheral blood smear images for AI-powered analysis
- 📊 **Training Dataset Builder**: Collect and label images for model fine-tuning
- 🏥 **Clinical Decision Support**: AI-generated recommendations for each classification result
- ⚠️ **Emergency APL Detection**: Automatic alerts for Acute Promyelocytic Leukemia

## Cell Types Classified

1. Normal Lymphocyte
2. Normal Monocyte
3. Myeloblast
4. Lymphoblast
5. AP Promyelocytic (APL)
6. Monoblast
7. Atypical Lymphocyte

## Setup

### Environment Variables

Create a `.env` file with your Supabase credentials:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_STORAGE_BUCKET=images
```

### Requirements

See `requirements_spaces.txt` for dependencies.

## Usage

1. Upload blood smear images (JPG, PNG)
2. Click "Analyze Image" for AI classification
3. Label images correctly for training dataset
4. Export training dataset for model fine-tuning

## Medical Disclaimer

**This tool is for research and educational purposes only.**
**Always consult with qualified hematologists for clinical decisions.**

## License

MIT License
