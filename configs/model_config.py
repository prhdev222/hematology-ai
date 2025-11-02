"""
Model Architecture Configuration for Hematological Cell Classification
Based on research findings for medical cell classification
"""

import torch
import torch.nn as nn
from monai.networks.nets import DenseNet121, EfficientNet, ResNet
from monai.networks.layers import Conv, Dropout
from monai.networks.blocks import UnetBasicBlock, UnetResBlock, UnetUpBlock

# Model architecture selection based on research findings
MODEL_ARCHITECTURES = {
    "primary": "DenseNet121",  # Research shows 98.15% COVID-19 detection accuracy
    "alternative": "EfficientNet",  # Research shows 94.30% ALL classification F1-score  
    "segmentation": "UNet",   # For cell segmentation tasks
    "ensembling": ["DenseNet121", "EfficientNet"]  # Ensemble for best performance
}

# CNN Architecture Configuration
class HematologyCNNConfig:
    """Configuration for CNN architectures optimized for cell classification"""
    
    # DenseNet121 Configuration (Primary Model)
    densenet_config = {
        "model_name": "DenseNet121",
        "pretrained": True,
        "feature_extraction": False,  # End-to-end training
        "num_classes": 5,  # Normal lymphocyte, monocyte, myeloblast, lymphoblast, APL
        "dropout_rate": 0.3,
        "fc_layer_size": 512,
        "final_activation": "softmax",
        
        # DenseNet specific parameters
        "growth_rate": 32,
        "block_config": (6, 12, 24, 16),
        "num_init_features": 64,
        "bn_size": 4,
        "drop_rate": 0.0,
        
        # Transfer learning strategy
        "freeze_features": False,  # Don't freeze - small dataset
        "learning_rate": 1e-4,
        "weight_decay": 1e-4
    }
    
    # EfficientNet Configuration (Alternative Model)  
    efficientnet_config = {
        "model_name": "EfficientNet",
        "variant": "b3",  # Research shows best performance
        "pretrained": True,
        "num_classes": 5,
        "dropout_rate": 0.3,
        
        # EfficientNet specific parameters
        "depth_multiplier": 1.2,
        "width_multiplier": 1.4,
        "resolution": 300,  # Optimal input size
        "drop_connect_rate": 0.2,
        
        # Training configuration
        "learning_rate": 2e-4,
        "weight_decay": 1e-5,
        "optimizer": "AdamW"
    }
    
    # Custom CNN for specialized features (Auer rods, chromatin texture)
    custom_cnn_config = {
        "model_name": "CustomCellCNN",
        "input_channels": 3,  # RGB images
        "num_classes": 5,
        
        # Architecture
        "conv_layers": [
            {"filters": 64, "kernel_size": 3, "pool": True},
            {"filters": 128, "kernel_size": 3, "pool": True}, 
            {"filters": 256, "kernel_size": 3, "pool": True},
            {"filters": 512, "kernel_size": 3, "pool": False}
        ],
        
        # Specialized feature extraction
        "feature_blocks": {
            "chromatin_texture": True,      # For blast cell detection
            "nucleoli_detection": True,     # For malignancy assessment  
            "granule_analysis": True,       # For APL detection
            "auer_rod_detection": True      # Critical for AML/APL classification
        },
        
        # Attention mechanisms
        "attention_mechanisms": {
            "spatial_attention": True,      # Focus on cellular regions
            "channel_attention": True,      # Feature importance weighting
            "multi_scale_attention": True   # Multi-resolution features
        },
        
        # Regularization
        "dropout_rate": 0.4,
        "batch_normalization": True,
        "layer_normalization": True
    }

# Training Configuration  
def get_training_config():
    """Training configuration optimized for medical cell classification"""
    
    training_config = {
        # Optimizer settings
        "optimizer": {
            "name": "AdamW",
            "learning_rate": 1e-4,
            "weight_decay": 1e-4,
            "betas": (0.9, 0.999),
            "eps": 1e-8
        },
        
        # Learning rate scheduling
        "lr_scheduler": {
            "name": "CosineAnnealingLR", 
            "T_max": 50,  # epochs
            "eta_min": 1e-6
        },
        
        # Loss function (handle class imbalance)
        "loss_function": {
            "name": "FocalLoss",
            "alpha": [1.0, 1.2, 5.0, 3.0, 10.0],  # Class weights for imbalance
            "gamma": 2.0,  # Focal loss gamma parameter
            "reduction": "mean"
        },
        
        # Training parameters
        "training": {
            "epochs": 100,
            "early_stopping": {
                "patience": 15,
                "monitor": "val_f1_score",
                "min_delta": 0.001,
                "restore_best_weights": True
            },
            
            # Gradient clipping for stability
            "gradient_clipping": {
                "max_norm": 1.0,
                "norm_type": 2
            },
            
            # Mixed precision training
            "mixed_precision": True,
            
            # Regularization
            "label_smoothing": 0.1,
            "weight_decay": 1e-4
        },
        
        # Clinical validation metrics
        "metrics": {
            "primary": "f1_score",      # Balanced metric for imbalanced data
            "secondary": ["accuracy", "precision", "recall"],
            
            # Critical clinical metrics
            "clinical": {
                "apl_sensitivity": 1.0,      # Highest priority - patient safety
                "blast_sensitivity": 0.95,   # Catch all blast cells
                "apl_specificity": 0.90,     # Avoid false APL alarms
                "normal_specificity": 0.85   # Reduce false alarms
            }
        }
    }
    
    return training_config

# Model ensembling configuration
def get_ensemble_config():
    """Configuration for model ensembling based on research findings"""
    
    ensemble_config = {
        "models": [
            {
                "name": "DenseNet121_primary",
                "weight": 0.4,  # Highest weight based on research performance
                "model_config": "densenet_config"
            },
            {
                "name": "EfficientNet_secondary", 
                "weight": 0.35,
                "model_config": "efficientnet_config"
            },
            {
                "name": "CustomCNN_specialized",
                "weight": 0.25,
                "model_config": "custom_cnn_config"
            }
        ],
        
        "ensembling_method": "weighted_average",  # Weighted by validation performance
        
        # Meta-learning for final classification
        "meta_learner": {
            "enabled": True,
            "architecture": "LogisticRegression",  # Simple but effective
            "input_features": "model_probabilities",
            "training_strategy": "stacking"
        }
    }
    
    return ensemble_config

# Model architecture configuration loaded
# Primary model: {MODEL_ARCHITECTURES['primary']}
# Models in ensemble: {len(MODEL_ARCHITECTURES['ensembling'])}
# Training configuration: Ready