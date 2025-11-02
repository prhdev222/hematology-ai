"""
Main Configuration File for MONAI Hematological Cell Classification Project
Integrates all configuration components for the 5-step pipeline
"""

import os
import torch
from pathlib import Path
from configs.class_mapping import CLASS_MAPPING, CELL_TYPES, DATASET_CONFIG, CLINICAL_PRIORITIES
from configs.data_config import get_monai_transforms, get_medical_preprocessing, get_dataset_splits
from configs.model_config import MODEL_ARCHITECTURES, HematologyCNNConfig, get_training_config, get_ensemble_config

# Project configuration
PROJECT_CONFIG = {
    "name": "MONAI_Hematology_Classifier",
    "version": "1.0.0", 
    "description": "5-Step Hematological Cell Classification for Clinical Decision Support",
    
    # Paths
    "base_path": Path(__file__).parent.parent,
    "data_path": Path(__file__).parent.parent / "data",
    "models_path": Path(__file__).parent.parent / "models",
    "logs_path": Path(__file__).parent.parent / "logs",
    "outputs_path": Path(__file__).parent.parent / "outputs",
    
    # Random seed for reproducibility
    "random_seed": 42,
    
    # Device configuration
    "device": "cuda" if torch.cuda.is_available() else "cpu",
    "gpu_id": 0 if torch.cuda.is_available() else None,
    
    # Logging configuration
    "logging": {
        "level": "INFO",
        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        "file": str(Path(__file__).parent.parent / "logs" / "training.log")
    }
}

# 5-Step Pipeline Configuration
PIPELINE_CONFIG = {
    "steps": [
        {
            "step": 1,
            "name": "WBC Detection & Segmentation",
            "task": "segmentation",
            "model": "UNet",
            "input": "blood_smear_image",
            "output": "wbc_masks",
            "target_classes": ["background", "wbc"],
            "medical_priority": "medium",
            "clinical_action": "Isolate WBCs for detailed analysis"
        },
        
        {
            "step": 2, 
            "name": "Nuclear Morphology Classification",
            "task": "classification",
            "model": "DenseNet121",
            "input": "segmented_wbc",
            "output": "nuclear_type",
            "target_classes": ["multilobulated_nucleus", "mononuclear_nucleus"],
            "medical_priority": "medium",
            "clinical_action": "Filter for mononuclear cells (lymphocyte, monocyte, blast)"
        },
        
        {
            "step": 3,
            "name": "Mononuclear Cell Classification", 
            "task": "classification",
            "model": "EfficientNet",
            "input": "mononuclear_cells",
            "output": "cell_type_basic",
            "target_classes": ["normal_lymphocyte", "normal_monocyte", "blast_cell"],
            "medical_priority": "high",
            "clinical_action": "Identify blast cells requiring oncology referral"
        },
        
        {
            "step": 4,
            "name": "Blast Cell Classification",
            "task": "classification", 
            "model": "DenseNet121",
            "input": "blast_cells",
            "output": "blast_subtype",
            "target_classes": ["myeloblast", "lymphoblast"],
            "medical_priority": "critical",
            "clinical_action": "Determine treatment pathway (AML vs ALL)"
        },
        
        {
            "step": 5,
            "name": "APL Subtype Detection",
            "task": "classification",
            "model": "CustomCNN",
            "input": "myeloblast_cells", 
            "output": "ap_subtype",
            "target_classes": ["non_apl_myeloblast", "ap_promyelocytic"],
            "medical_priority": "emergency",
            "clinical_action": "Immediate ATRA/ATO treatment for APL"
        }
    ],
    
    # Pipeline execution strategy
    "execution": {
        "mode": "sequential",  # sequential or parallel
        "batch_processing": True,
        "error_handling": "continue",  # continue or stop on error
        "cache_results": True,
        "intermediate_saving": True
    }
}

# Clinical Decision Support Configuration
CLINICAL_CONFIG = {
    "decision_support": {
        "enabled": True,
        "confidence_threshold": 0.8,
        
        # Clinical thresholds for each classification step
        "thresholds": {
            "blast_detection": 0.9,      # High confidence for blast detection
            "apl_detection": 0.95,       # Very high confidence for APL
            "normal_classification": 0.7  # Lower threshold for normal classification
        },
        
        # Emergency protocols
        "emergency_protocols": {
            "apl_detected": {
                "priority": "immediate",
                "action": "alert_hematologist",
                "message": "AP PROMYELOCYTIC LEUKEMIA DETECTED - START ATRA/ATO IMMEDIATELY",
                "notification": ["email", "sms", "phone"],
                "escalation_time": "0_minutes"
            },
            
            "high_blast_count": {
                "priority": "urgent",
                "action": "urgent_consultation",
                "message": "HIGH BLAST COUNT - IMMEDIATE ONCOLOGY CONSULTATION REQUIRED",
                "notification": ["email"],
                "escalation_time": "30_minutes"
            }
        }
    },
    
    # Report generation
    "report_generation": {
        "enabled": True,
        "format": "pdf",  # pdf, html, json
        "include_visualizations": True,
        "include_grad_cam": True,
        "clinical_notes": True,
        "confidence_scores": True
    }
}

# Model Deployment Configuration
DEPLOYMENT_CONFIG = {
    "model_serving": {
        "enabled": False,  # Set to True for production deployment
        "framework": "FastAPI",  # or "Flask", "TensorFlow Serving"
        "port": 8000,
        "host": "0.0.0.0",
        
        # Model versioning
        "versioning": {
            "enabled": True,
            "model_registry": "local",  # or "mlflow", "wandb"
            "auto_increment": True
        },
        
        # Performance monitoring
        "monitoring": {
            "latency_threshold": 2.0,  # seconds
            "throughput_target": 10,   # requests per minute
            "error_rate_threshold": 0.05
        }
    },
    
    # Integration with laboratory systems
    "lab_integration": {
        "dicom_support": False,  # Future enhancement
        "hl7_messaging": False,  # Future enhancement  
        " laboratory信息系统": False,  # Chinese LIMS integration
        "file_watch": {
            "enabled": True,
            "watch_directory": "/path/to/lab/images",
            "processed_directory": "/path/to/processed/results"
        }
    }
}

def get_complete_config():
    """Get complete configuration dictionary"""
    
    config = {
        "project": PROJECT_CONFIG,
        "classes": CLASS_MAPPING,
        "cell_types": CELL_TYPES,
        "dataset": DATASET_CONFIG,
        "clinical_priorities": CLINICAL_PRIORITIES,
        "pipeline": PIPELINE_CONFIG,
        "clinical": CLINICAL_CONFIG,
        "deployment": DEPLOYMENT_CONFIG,
        "models": MODEL_ARCHITECTURES,
        "training": get_training_config(),
        "ensemble": get_ensemble_config(),
        "preprocessing": get_medical_preprocessing(),
        "splits": get_dataset_splits(),
        
        # Add MONAI transforms
        "transforms": {
            "train": get_monai_transforms()[0],
            "val": get_monai_transforms()[1]
        }
    }
    
    return config

# Utility functions
def validate_config(config):
    """Validate configuration settings"""
    
    validation_errors = []
    
    # Check paths exist
    for path_key in ["data_path", "models_path", "logs_path", "outputs_path"]:
        if not config["project"][path_key].exists():
            validation_errors.append(f"Path does not exist: {path_key}")
    
    # Check class mapping consistency
    expected_classes = set(CELL_TYPES.keys())
    for step_config in config["pipeline"]["steps"]:
        step_classes = set(step_config["target_classes"])
        if not step_classes.issubset(expected_classes):
            validation_errors.append(f"Unknown classes in step {step_config['step']}: {step_classes - expected_classes}")
    
    return validation_errors

def print_config_summary():
    """Print configuration summary"""
    
    config = get_complete_config()
    
    print("MONAI Hematological Cell Classification System")
    print("=" * 60)
    print(f"Project: {config['project']['name']}")
    print(f"Cell Types: {len(config['cell_types'])}")
    print(f"Pipeline Steps: {len(config['pipeline']['steps'])}")
    print(f"Primary Model: {config['models']['primary']}")
    print(f"Device: {config['project']['device']}")
    print(f"Emergency Protocols: {len(config['clinical']['decision_support']['emergency_protocols'])}")
    print("=" * 60)

if __name__ == "__main__":
    print_config_summary()
    
    # Validate configuration
    config = get_complete_config()
    errors = validate_config(config)
    
    if errors:
        print("Configuration validation errors:")
        for error in errors:
            print(f"   - {error}")
    else:
        print("Configuration validation passed!")