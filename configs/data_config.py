"""
MONAI Data Configuration for Hematological Cell Classification
Configuration for 5-step pipeline data loading and preprocessing
"""

from monai.transforms import (
    Compose, LoadImaged, EnsureChannelFirstd, Orientationd, Spacingd,
    NormalizeIntensityd, RandRotate90d, RandFlipd, RandGaussianNoised,
    RandAdjustContrastd, Resized, ToTensorD
)
from monai.data import CacheDataset, DataLoader
import numpy as np
import torch

# Image preprocessing configuration
IMG_SIZE = 256
PATCH_SIZE = 64  # For patch-based processing if needed
BATCH_SIZE = 8
NUM_WORKERS = 4

# MONAI Transform Configuration for Medical Images
def get_monai_transforms():
    """Get MONAI transforms for hematological cell classification"""
    
    # Training transforms with augmentation
    train_transforms = Compose([
        # Load and prepare image
        LoadImaged(keys=["image"], reader="PILReader"),
        EnsureChannelFirstd(keys=["image"]),
        
        # Orientation and spacing (2D blood smear)
        Orientationd(keys=["image"], axcodes="LPS"),
        
        # Spatial transformations
        Spacingd(keys=["image"], pixdim=(1.0, 1.0), mode="bilinear"),
        
        # Intensity normalization for medical images
        NormalizeIntensityd(keys=["image"], channel_wise=True),
        
        # Data augmentation for training
        RandRotate90d(keys=["image"], prob=0.5),
        RandFlipd(keys=["image"], prob=0.5, spatial_axis=0),
        RandFlipd(keys=["image"], prob=0.5, spatial_axis=1),
        
        # Elastic deformation for cellular morphology
        # Note: RandElasticd removed due to compatibility issues
        # If needed, use RandAffined or Rand2DElasticd instead
        # Rand2DElasticd(keys=["image"], sigma_range=(5, 8), 
        #               magnitude_range=(50, 150), prob=0.7),
        
        # Intensity augmentation
        RandGaussianNoised(keys=["image"], prob=0.3, std=0.1),
        RandAdjustContrastd(keys=["image"], prob=0.3, gamma=(0.8, 1.2)),
        
        # Resize for consistent input
        Resized(keys=["image"], spatial_size=(IMG_SIZE, IMG_SIZE), mode="area"),
        
        # Ensure correct dtype
        ToTensorD(keys=["image", "label"], dtype=torch.float32)
    ])
    
    # Validation/test transforms (no augmentation)
    val_transforms = Compose([
        LoadImaged(keys=["image"], reader="PILReader"),
        EnsureChannelFirstd(keys=["image"]),
        Orientationd(keys=["image"], axcodes="LPS"),
        Spacingd(keys=["image"], pixdim=(1.0, 1.0), mode="bilinear"),
        NormalizeIntensityd(keys=["image"], channel_wise=True),
        Resized(keys=["image"], spatial_size=(IMG_SIZE, IMG_SIZE), mode="area"),
        ToTensorD(keys=["image", "label"], dtype=torch.float32)
    ])
    
    return train_transforms, val_transforms

# Data loading configuration
def create_dataloader_config():
    """Create data loader configuration for MONAI"""
    
    dataloader_config = {
        "train": {
            "batch_size": BATCH_SIZE,
            "shuffle": True,
            "num_workers": NUM_WORKERS,
            "pin_memory": True,
            "drop_last": True
        },
        "val": {
            "batch_size": BATCH_SIZE,
            "shuffle": False, 
            "num_workers": NUM_WORKERS,
            "pin_memory": True,
            "drop_last": False
        },
        "test": {
            "batch_size": BATCH_SIZE,
            "shuffle": False,
            "num_workers": NUM_WORKERS, 
            "pin_memory": True,
            "drop_last": False
        }
    }
    
    return dataloader_config

# Medical image specific preprocessing
def get_medical_preprocessing():
    """Medical image specific preprocessing pipeline"""
    
    preprocessing_config = {
        # Histopathology staining normalization
        "stain_normalization": True,
        "stain_method": "macenko",  # Macenko method for H&E normalization
        
        # Cell segmentation preprocessing
        "segmentation_preprocessing": {
            "clahe": True,           # Contrast Limited Adaptive Histogram Equalization
            "cl_ahe_kernel_size": (8, 8),
            "cl_ahe_clip_limit": 2.0,
            
            # Denoising
            "gaussian_filter": True,
            "gaussian_sigma": 1.0,
            
            # Edge enhancement for cellular boundaries
            "unsharp_masking": True,
            "unsharp_sigma": 2.0,
            "unsharp_amount": 1.0
        },
        
        # Feature enhancement for blast detection
        "blast_enhancement": {
            "chromatin_analysis": True,  # Texture analysis for chromatin patterns
            "nucleoli_detection": True,   # Enhance nucleoli visibility
            "granule_detection": True,    # Cytoplasmic granule analysis
            
            # Auer rod specific preprocessing
            "auer_rod_enhancement": {
                "rod_detection_kernel": np.array([[-1, -1, -1], 
                                                [-1,  8, -1], 
                                                [-1, -1, -1]]),
                "contrast_stretching": True,
                "local_enhancement": True
            }
        },
        
        # Normalization strategies
        "normalization": {
            "method": "z_score",      # z-score normalization
            "channel_wise": True,      # Normalize each channel separately
            "clip_outliers": True,     # Clip extreme values
            "percentile_range": (1, 99)  # Robust normalization
        }
    }
    
    return preprocessing_config

# Dataset split configuration
def get_dataset_splits():
    """Configuration for dataset splits"""
    
    split_config = {
        "splits": {
            "train": 0.70,
            "val": 0.15, 
            "test": 0.15
        },
        
        # Stratification by cell type
        "stratify": {
            "enabled": True,
            "stratify_column": "cell_type",
            "ensure_min_samples": 50  # Minimum samples per class per split
        },
        
        # Cross-validation configuration
        "cross_validation": {
            "enabled": False,
            "n_folds": 5,
            "random_state": 42
        }
    }
    
    return split_config

# MONAI data configuration loaded
# Image size: {IMG_SIZE}x{IMG_SIZE}
# Batch size: {BATCH_SIZE}
# Preprocessing pipelines configured