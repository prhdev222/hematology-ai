"""
MONAI Data Loader for Hematological Cell Classification
Implements 5-step classification pipeline data processing
"""

import os
import json
import torch
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from PIL import Image

from monai.data import CacheDataset, DataLoader, Dataset
from monai.transforms import Compose, LoadImaged, EnsureChannelFirstd, ToTensorD

from configs.main_config import get_complete_config
from configs.data_config import get_monai_transforms, get_medical_preprocessing

class HematologyDataLoader:
    """
    Data loader for hematological cell classification
    Handles 5-step pipeline data loading and preprocessing
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.transforms = get_monai_transforms()
        self.preprocessing = get_medical_preprocessing()
        
        # Data paths
        self.data_path = Path(config["project"]["data_path"])
        self.raw_data_path = self.data_path / "raw"
        self.processed_data_path = self.data_path / "processed" 
        self.splits_path = self.data_path / "splits"
        
        # Create directories if they don't exist
        for path in [self.raw_data_path, self.processed_data_path, self.splits_path]:
            path.mkdir(parents=True, exist_ok=True)
    
    def create_sample_dataset_structure(self):
        """Create sample dataset structure for demonstration"""
        
        print("📁 Creating sample dataset structure...")
        
        # Create sample cell type directories
        cell_types = ["normal_lymphocyte", "normal_monocyte", "myeloblast", "lymphoblast", "ap_promyelocytic"]
        
        for cell_type in cell_types:
            (self.raw_data_path / cell_type).mkdir(exist_ok=True)
            (self.processed_data_path / cell_type).mkdir(exist_ok=True)
        
        # Create metadata file
        metadata = {
            "dataset_info": {
                "total_samples": 0,
                "cell_types": cell_types,
                "creation_date": "2025-11-01",
                "version": "1.0"
            },
            "cell_type_mapping": {
                "normal_lymphocyte": {"class_id": 0, "clinical_priority": "normal"},
                "normal_monocyte": {"class_id": 1, "clinical_priority": "normal"},
                "myeloblast": {"class_id": 2, "clinical_priority": "high"},
                "lymphoblast": {"class_id": 3, "clinical_priority": "high"},
                "ap_promyelocytic": {"class_id": 4, "clinical_priority": "emergency"}
            }
        }
        
        # Save metadata
        with open(self.raw_data_path / "metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        print(f"✅ Sample dataset structure created")
        print(f"📊 Cell types: {len(cell_types)}")
        print(f"📁 Raw data path: {self.raw_data_path}")
        
        return metadata
    
    def prepare_dataset_splits(self, metadata: Dict) -> Dict:
        """Prepare train/val/test splits for each classification step"""
        
        print("🔄 Preparing dataset splits...")
        
        splits_config = self.config["splits"]
        split_ratios = splits_config["splits"]
        
        # Sample file preparation (in real scenario, this would load actual files)
        sample_data = {}
        for cell_type in metadata["dataset_info"]["cell_types"]:
            # Generate sample file list (replace with actual file loading)
            sample_files = [f"sample_{cell_type}_{i}.png" for i in range(100)]
            sample_data[cell_type] = sample_files
        
        # Create stratified splits
        train_files, val_files, test_files = [], [], []
        
        for cell_type, files in sample_data.items():
            n_files = len(files)
            n_train = int(n_files * split_ratios["train"])
            n_val = int(n_files * split_ratios["val"])
            n_test = n_files - n_train - n_val
            
            # Shuffle files
            np.random.seed(self.config["project"]["random_seed"])
            shuffled_files = np.random.permutation(files)
            
            # Split files
            train_split = shuffled_files[:n_train]
            val_split = shuffled_files[n_train:n_train + n_val]
            test_split = shuffled_files[n_train + n_val:]
            
            # Add to main lists with metadata
            for split_name, split_files in [("train", train_split), ("val", val_split), ("test", test_split)]:
                for file in split_files:
                    file_info = {
                        "image": str(self.raw_data_path / cell_type / file),
                        "label": self.config["classes"]["clinical_decision"][cell_type],
                        "cell_type": cell_type,
                        "file_path": file,
                        "step3_label": self._get_step3_label(cell_type),
                        "step4_label": self._get_step4_label(cell_type),
                        "step5_label": self._get_step5_label(cell_type)
                    }
                    
                    if split_name == "train":
                        train_files.append(file_info)
                    elif split_name == "val":
                        val_files.append(file_info)
                    else:
                        test_files.append(file_info)
        
        # Save splits
        splits_data = {
            "train": train_files,
            "val": val_files, 
            "test": test_files,
            "metadata": {
                "split_ratios": split_ratios,
                "total_files": len(train_files) + len(val_files) + len(test_files),
                "random_seed": self.config["project"]["random_seed"]
            }
        }
        
        # Save split files
        for split_name, files in [("train", train_files), ("val", val_files), ("test", test_files)]:
            with open(self.splits_path / f"{split_name}_split.json", "w") as f:
                json.dump(files, f, indent=2)
        
        print(f"✅ Dataset splits prepared:")
        print(f"   📊 Train: {len(train_files)} files")
        print(f"   📊 Val: {len(val_files)} files")
        print(f"   📊 Test: {len(test_files)} files")
        
        return splits_data
    
    def _get_step3_label(self, cell_type: str) -> int:
        """Get label for Step 3 (Mononuclear cell classification)"""
        step3_mapping = {
            "normal_lymphocyte": 0,  # normal_lymphocyte
            "normal_monocyte": 1,    # normal_monocyte
            "myeloblast": 2,         # blast_cell
            "lymphoblast": 2,        # blast_cell
            "ap_promyelocytic": 2    # blast_cell
        }
        return step3_mapping.get(cell_type, 0)
    
    def _get_step4_label(self, cell_type: str) -> int:
        """Get label for Step 4 (Blast classification)"""
        step4_mapping = {
            "myeloblast": 0,         # myeloblast
            "lymphoblast": 1,        # lymphoblast
            "ap_promyelocytic": 0    # myeloblast (APL is subtype of AML)
        }
        return step4_mapping.get(cell_type, -1)  # -1 for non-blast cells
    
    def _get_step5_label(self, cell_type: str) -> int:
        """Get label for Step 5 (APL detection)"""
        step5_mapping = {
            "ap_promyelocytic": 1,   # ap_promyelocytic
            "myeloblast": 0,         # non_apl_myeloblast
            "lymphoblast": -1,       # not applicable
            "normal_lymphocyte": -1, # not applicable
            "normal_monocyte": -1    # not applicable
        }
        return step5_mapping.get(cell_type, -1)
    
    def load_splits(self, split_name: str) -> List[Dict]:
        """Load data split for training/validation/testing"""
        
        split_file = self.splits_path / f"{split_name}_split.json"
        
        if not split_file.exists():
            raise FileNotFoundError(f"Split file not found: {split_file}")
        
        with open(split_file, "r") as f:
            files = json.load(f)
        
        return files
    
    def create_monai_dataset(self, split_name: str) -> Dataset:
        """Create MONAI dataset from split data"""
        
        files = self.load_splits(split_name)
        
        # Load transforms based on split type
        if split_name == "train":
            transforms = self.transforms[0]  # Training transforms with augmentation
        else:
            transforms = self.transforms[1]  # Validation/test transforms
        
        # Create MONAI dataset
        dataset = Dataset(data=files, transform=transforms)
        
        print(f"📦 MONAI dataset created for {split_name}: {len(files)} samples")
        return dataset
    
    def create_data_loaders(self) -> Dict[str, DataLoader]:
        """Create data loaders for all splits"""
        
        print("🚀 Creating data loaders...")
        
        dataloaders = {}
        
        for split_name in ["train", "val", "test"]:
            dataset = self.create_monai_dataset(split_name)
            
            # Get loader configuration
            loader_config = self.config["data"]["dataloader_config"][split_name]
            
            # Create data loader
            dataloader = DataLoader(
                dataset,
                batch_size=loader_config["batch_size"],
                shuffle=loader_config["shuffle"],
                num_workers=loader_config["num_workers"],
                pin_memory=loader_config["pin_memory"],
                drop_last=loader_config.get("drop_last", False)
            )
            
            dataloaders[split_name] = dataloader
            
            print(f"   📦 {split_name}: {len(dataloader)} batches")
        
        return dataloaders
    
    def get_class_distribution(self, split_name: str) -> Dict:
        """Get class distribution for a data split"""
        
        files = self.load_splits(split_name)
        
        distribution = {}
        for file_info in files:
            cell_type = file_info["cell_type"]
            distribution[cell_type] = distribution.get(cell_type, 0) + 1
        
        return distribution
    
    def validate_data(self) -> bool:
        """Validate dataset integrity"""
        
        print("🔍 Validating dataset...")
        
        validation_issues = []
        
        # Check if split files exist
        for split in ["train", "val", "test"]:
            split_file = self.splits_path / f"{split}_split.json"
            if not split_file.exists():
                validation_issues.append(f"Missing split file: {split_file}")
        
        # Check class distribution
        for split in ["train", "val", "test"]:
            if (self.splits_path / f"{split}_split.json").exists():
                distribution = self.get_class_distribution(split)
                min_samples = self.config["dataset"].get("min_samples_per_class", 10)
                
                for cell_type, count in distribution.items():
                    if count < min_samples:
                        validation_issues.append(
                            f"{split} split: {cell_type} has only {count} samples (minimum: {min_samples})"
                        )
        
        if validation_issues:
            print("❌ Validation failed:")
            for issue in validation_issues:
                print(f"   - {issue}")
            return False
        else:
            print("✅ Dataset validation passed!")
            return True

def main():
    """Main function to demonstrate data loader usage"""
    
    print("🏥 MONAI Hematological Cell Classification - Data Loader")
    print("=" * 70)
    
    # Load configuration
    config = get_complete_config()
    
    # Initialize data loader
    data_loader = HematologyDataLoader(config)
    
    # Create sample dataset structure
    metadata = data_loader.create_sample_dataset_structure()
    
    # Prepare dataset splits
    splits_data = data_loader.prepare_dataset_splits(metadata)
    
    # Validate data
    if data_loader.validate_data():
        print("📦 Creating MONAI datasets...")
        
        # Create data loaders
        dataloaders = data_loader.create_data_loaders()
        
        # Display class distribution
        print("\n📊 Class Distribution:")
        for split_name in ["train", "val", "test"]:
            distribution = data_loader.get_class_distribution(split_name)
            print(f"\n{split_name.upper()}:")
            for cell_type, count in distribution.items():
                print(f"   {cell_type}: {count} samples")
    
    print("\n✅ Data loader setup completed!")

if __name__ == "__main__":
    main()