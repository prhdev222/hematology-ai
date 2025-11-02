"""
MONAI Model Architectures for Hematological Cell Classification
Implements CNN models optimized for medical cell classification
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, List, Optional, Tuple

from monai.networks.nets import DenseNet121, EfficientNet
from monai.networks.blocks import UnetBasicBlock, UnetResBlock, UnetUpBlock
from monai.networks.layers import Conv

from configs.main_config import get_complete_config
from configs.model_config import HematologyCNNConfig, MODEL_ARCHITECTURES

class HematologyDenseNet(DenseNet121):
    """DenseNet121 optimized for hematological cell classification"""
    
    def __init__(self, num_classes: int = 5, dropout_rate: float = 0.3, 
                 pretrained: bool = True, **kwargs):
        super().__init__(
            num_classes=num_classes,
            pretrained=pretrained,
            dropout_rate=dropout_rate,
            **kwargs
        )
        
        # Custom final layers for medical classification
        self.classifier = nn.Sequential(
            nn.Dropout(dropout_rate),
            nn.Linear(self.classifier.in_features, 512),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout_rate * 0.5),
            nn.Linear(512, num_classes)
        )
        
        # Initialize custom layers
        self._initialize_custom_layers()
    
    def _initialize_custom_layers(self):
        """Initialize custom classifier layers"""
        for module in self.classifier.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                nn.init.constant_(module.bias, 0)
    
    def forward(self, x):
        """Forward pass with feature extraction"""
        features = super().forward(x)
        return features

class HematologyEfficientNet(EfficientNet):
    """EfficientNet optimized for hematological cell classification"""
    
    def __init__(self, model_name: str = "efficientnet-b3", num_classes: int = 5,
                 dropout_rate: float = 0.3, pretrained: bool = True, **kwargs):
        super().__init__(
            model_name=model_name,
            num_classes=num_classes,
            pretrained=pretrained,
            dropout_rate=dropout_rate,
            **kwargs
        )
        
        # Custom head for medical classification
        self.classifier = nn.Sequential(
            nn.Dropout(dropout_rate),
            nn.Linear(self.classifier.in_features, 256),
            nn.ReLU(inplace=True),
            nn.BatchNorm1d(256),
            nn.Dropout(dropout_rate * 0.5),
            nn.Linear(256, num_classes)
        )
        
        self._initialize_custom_layers()
    
    def _initialize_custom_layers(self):
        """Initialize custom classifier layers"""
        for module in self.classifier.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                nn.init.constant_(module.bias, 0)
    
    def forward(self, x):
        """Forward pass with feature extraction"""
        features = super().forward(x)
        return features

class CustomCellCNN(nn.Module):
    """Custom CNN specialized for hematological cell features"""
    
    def __init__(self, input_channels: int = 3, num_classes: int = 5,
                 dropout_rate: float = 0.4, **kwargs):
        super().__init__()
        
        self.input_channels = input_channels
        self.num_classes = num_classes
        
        # Feature extraction blocks
        self.conv_blocks = nn.ModuleList()
        
        # First block
        self.conv_blocks.append(nn.Sequential(
            nn.Conv2d(input_channels, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2)
        ))
        
        # Intermediate blocks
        filters = [128, 256, 512]
        for i, f in enumerate(filters):
            self.conv_blocks.append(nn.Sequential(
                nn.Conv2d(filters[i-1], f, kernel_size=3, padding=1),
                nn.BatchNorm2d(f),
                nn.ReLU(inplace=True),
                nn.Conv2d(f, f, kernel_size=3, padding=1),
                nn.BatchNorm2d(f),
                nn.ReLU(inplace=True),
                nn.MaxPool2d(2)
            ))
        
        # Feature extraction for specialized features
        self.chromatin_block = self._create_specialized_block(512, 64)
        self.nucleoli_block = self._create_specialized_block(512, 64)
        self.granule_block = self._create_specialized_block(512, 64)
        self.auer_rod_block = self._create_specialized_block(512, 64)
        
        # Global pooling
        self.global_pool = nn.AdaptiveAvgPool2d((1, 1))
        
        # Classifier
        feature_size = 512 + 4 * 64  # Main features + specialized features
        self.classifier = nn.Sequential(
            nn.Linear(feature_size, 1024),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout_rate),
            nn.Linear(1024, 512),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout_rate * 0.5),
            nn.Linear(512, num_classes)
        )
        
        self._initialize_weights()
    
    def _create_specialized_block(self, in_channels: int, out_channels: int) -> nn.Module:
        """Create specialized feature extraction block"""
        return nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )
    
    def _initialize_weights(self):
        """Initialize model weights"""
        for m in self.modules():
            if isinstance(m, nn.Conv2d):
                nn.init.kaiming_normal_(m.weight, mode='fan_out', nonlinearity='relu')
            elif isinstance(m, nn.BatchNorm2d):
                nn.init.constant_(m.weight, 1)
                nn.init.constant_(m.bias, 0)
            elif isinstance(m, nn.Linear):
                nn.init.normal_(m.weight, 0, 0.01)
                nn.init.constant_(m.bias, 0)
    
    def forward(self, x):
        """Forward pass with specialized feature extraction"""
        
        # Main feature extraction
        features = x
        for conv_block in self.conv_blocks:
            features = conv_block(features)
        
        # Specialized feature extraction
        chromatin_features = self.chromatin_block(features)
        nucleoli_features = self.nucleoli_block(features)
        granule_features = self.granule_block(features)
        auer_rod_features = self.auer_rod_block(features)
        
        # Global pooling
        main_features = self.global_pool(features)
        chromatin_pooled = self.global_pool(chromatin_features)
        nucleoli_pooled = self.global_pool(nucleoli_features)
        granule_pooled = self.global_pool(granule_features)
        auer_rod_pooled = self.global_pool(auer_rod_features)
        
        # Concatenate all features
        combined_features = torch.cat([
            main_features.flatten(1),
            chromatin_pooled.flatten(1),
            nucleoli_pooled.flatten(1),
            granule_pooled.flatten(1),
            auer_rod_pooled.flatten(1)
        ], dim=1)
        
        # Classification
        output = self.classifier(combined_features)
        
        return output

class CellSegmentationUNet(nn.Module):
    """U-Net for WBC segmentation (Step 1)"""
    
    def __init__(self, in_channels: int = 3, out_channels: int = 2):
        super().__init__()
        
        # Encoder (downsampling)
        self.enc1 = UnetResBlock(spatial_dims=2, in_channels=in_channels, out_channels=64)
        self.enc2 = UnetResBlock(spatial_dims=2, in_channels=64, out_channels=128)
        self.enc3 = UnetResBlock(spatial_dims=2, in_channels=128, out_channels=256)
        self.enc4 = UnetResBlock(spatial_dims=2, in_channels=256, out_channels=512)
        
        # Decoder (upsampling)
        self.dec4 = UnetUpBlock(spatial_dims=2, in_channels=512, out_channels=256)
        self.dec3 = UnetUpBlock(spatial_dims=2, in_channels=256, out_channels=128)
        self.dec2 = UnetUpBlock(spatial_dims=2, in_channels=128, out_channels=64)
        self.dec1 = UnetUpBlock(spatial_dims=2, in_channels=64, out_channels=32)
        
        # Final classification layer
        self.final_conv = nn.Conv2d(32, out_channels, kernel_size=1)
        
        self.pool = nn.MaxPool2d(2)
    
    def forward(self, x):
        """Forward pass for segmentation"""
        
        # Encoder
        enc1 = self.enc1(x)
        enc2 = self.enc2(self.pool(enc1))
        enc3 = self.enc3(self.pool(enc2))
        enc4 = self.enc4(self.pool(enc3))
        
        # Decoder
        dec4 = self.dec4(enc4)
        dec3 = self.dec3(dec4 + enc3)
        dec2 = self.dec2(dec3 + enc2)
        dec1 = self.dec1(dec2 + enc1)
        
        # Output
        output = self.final_conv(dec1)
        
        return output

class ModelEnsemble(nn.Module):
    """Ensemble of multiple models for robust classification"""
    
    def __init__(self, models_config: List[Dict]):
        super().__init__()
        
        self.models = nn.ModuleList()
        self.weights = []
        
        for model_config in models_config:
            # Create model based on type
            if model_config["model_type"] == "densenet":
                model = HematologyDenseNet(num_classes=model_config["num_classes"])
            elif model_config["model_type"] == "efficientnet":
                model = HematologyEfficientNet(model_name=model_config["variant"])
            elif model_config["model_type"] == "custom":
                model = CustomCellCNN(num_classes=model_config["num_classes"])
            else:
                raise ValueError(f"Unknown model type: {model_config['model_type']}")
            
            self.models.append(model)
            self.weights.append(model_config["weight"])
        
        # Normalize weights
        self.weights = torch.tensor(self.weights, dtype=torch.float32)
        self.weights = self.weights / self.weights.sum()
    
    def forward(self, x):
        """Forward pass through ensemble"""
        
        outputs = []
        
        for model in self.models:
            output = model(x)
            outputs.append(output)
        
        # Weighted ensemble
        ensemble_output = torch.zeros_like(outputs[0])
        
        for i, output in enumerate(outputs):
            ensemble_output += self.weights[i] * output
        
        return ensemble_output

def create_model(model_name: str, num_classes: int = 5, 
                 config: Optional[Dict] = None) -> nn.Module:
    """
    Factory function to create models
    
    Args:
        model_name: Name of the model architecture
        num_classes: Number of output classes
        config: Configuration dictionary
    
    Returns:
        Created model instance
    """
    
    if config is None:
        config = get_complete_config()
    
    model_config = config["models"]
    
    if model_name.lower() == "densenet121":
        model = HematologyDenseNet(num_classes=num_classes)
    elif model_name.lower() == "efficientnet":
        model = HematologyEfficientNet(model_name="efficientnet-b3", num_classes=num_classes)
    elif model_name.lower() == "customcnn":
        model = CustomCellCNN(num_classes=num_classes)
    elif model_name.lower() == "unet":
        model = CellSegmentationUNet()
    elif model_name.lower() == "ensemble":
        # Create ensemble configuration
        ensemble_models = [
            {"model_type": "densenet", "num_classes": num_classes, "weight": 0.4},
            {"model_type": "efficientnet", "num_classes": num_classes, "weight": 0.35},
            {"model_type": "custom", "num_classes": num_classes, "weight": 0.25}
        ]
        model = ModelEnsemble(ensemble_models)
    else:
        raise ValueError(f"Unknown model name: {model_name}")
    
    print(f"✅ Created model: {model_name}")
    print(f"📊 Parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    return model

def get_model_summary(model: nn.Module, input_size: Tuple[int, ...] = (3, 256, 256)):
    """Get model summary information"""
    
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    
    summary = {
        "total_parameters": total_params,
        "trainable_parameters": trainable_params,
        "model_size_mb": total_params * 4 / (1024 * 1024),  # Assuming float32
        "input_size": input_size,
        "output_classes": None  # Would need to infer from final layer
    }
    
    return summary

if __name__ == "__main__":
    print("🏗️ MONAI Hematology Model Architectures")
    print("=" * 50)
    
    # Test model creation
    models_to_test = ["DenseNet121", "EfficientNet", "CustomCNN"]
    
    for model_name in models_to_test:
        print(f"\n🔧 Testing {model_name}:")
        try:
            model = create_model(model_name, num_classes=5)
            summary = get_model_summary(model)
            print(f"   ✅ Created successfully")
            print(f"   📊 Parameters: {summary['total_parameters']:,}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print("\n✅ Model architecture testing completed!")