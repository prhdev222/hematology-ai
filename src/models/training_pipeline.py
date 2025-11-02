"""
MONAI Training Pipeline for Hematological Cell Classification
Handles imbalanced medical data with clinical validation
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
import logging
from datetime import datetime
import json
import matplotlib.pyplot as plt

from monai.networks.layers import FocalLoss
from monai.handlers import *
from monai.metrics import *
from monai.transforms import *
from monai.inferers import sliding_window_inference
from monai.utils import set_determinism

# Local imports
from src.data.data_loader import HematologyDataLoader
from src.models.model_architectures import create_model, ModelEnsemble
from configs.main_config import get_complete_config
from configs.class_mapping import CLINICAL_PRIORITIES

class FocalLossCustom(FocalLoss):
    """Custom Focal Loss for medical cell classification with class weights"""
    
    def __init__(self, alpha: List[float] = None, gamma: float = 2.0, 
                 reduction: str = "mean", weight: torch.Tensor = None):
        
        if alpha is None:
            alpha = [1.0, 1.2, 5.0, 3.0, 10.0]  # Class weights for imbalance
        
        super().__init__(alpha=alpha, gamma=gamma, reduction=reduction)
        
        if weight is not None:
            self.weight = weight
    
    def forward(self, inputs: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        """Forward pass with class imbalance handling"""
        
        # Convert targets to long
        targets = targets.long()
        
        # Calculate focal loss
        ce_loss = F.cross_entropy(inputs, targets, weight=self.weight, reduction='none')
        
        # Calculate focal weights
        pt = torch.exp(-ce_loss)
        focal_loss = (1 - pt) ** self.gamma * ce_loss
        
        if self.alpha is not None:
            alpha_factor = torch.gather(
                torch.tensor(self.alpha, device=inputs.device), 0, targets
            )
            focal_loss = alpha_factor * focal_loss
        
        if self.reduction == "mean":
            return focal_loss.mean()
        elif self.reduction == "sum":
            return focal_loss.sum()
        else:
            return focal_loss

class ClinicalMetrics:
    """Clinical validation metrics for hematological classification"""
    
    def __init__(self, clinical_priorities: Dict):
        self.clinical_priorities = clinical_priorities
        
        # Initialize MONAI metrics
        self.accuracy_metric = Accuracy()
        self.precision_metric = Precision(average='weighted')
        self.recall_metric = Recall(average='weighted')
        self.f1_metric = F1Score(average='weighted')
        
        # Custom clinical metrics
        self.sensitivity_metrics = {}
        self.specificity_metrics = {}
        
        # Initialize per-class metrics
        self.class_names = ["normal_lymphocyte", "normal_monocyte", "myeloblast", "lymphoblast", "ap_promyelocytic"]
        
        for class_name in self.class_names:
            # APL sensitivity is highest priority
            if class_name == "ap_promyelocytic":
                self.sensitivity_metrics[class_name] = Recall(average=None)
                self.specificity_metrics[class_name] = Specificity(average=None)
            elif class_name in ["myeloblast", "lymphoblast"]:
                self.sensitivity_metrics[class_name] = Recall(average=None)
                self.specificity_metrics[class_name] = Specificity(average=None)
    
    def compute_metrics(self, outputs: torch.Tensor, labels: torch.Tensor) -> Dict[str, float]:
        """Compute all metrics"""
        
        predictions = torch.argmax(outputs, dim=1)
        
        metrics = {}
        
        # Standard metrics
        metrics["accuracy"] = self.accuracy_metric(predictions, labels).item()
        metrics["precision"] = self.precision_metric(predictions, labels).item()
        metrics["recall"] = self.recall_metric(predictions, labels).item()
        metrics["f1_score"] = self.f1_metric(predictions, labels).item()
        
        # Clinical priority metrics
        apl_mask = (labels == 4)  # APL class
        if apl_mask.sum() > 0:
            apl_pred = predictions[apl_mask]
            apl_sensitivity = (apl_pred == 4).float().mean().item()
            metrics["apl_sensitivity"] = apl_sensitivity
        
        # Blast sensitivity (Step 3)
        blast_mask = (labels >= 2)  # Blast classes
        if blast_mask.sum() > 0:
            blast_pred = predictions[blast_mask]
            blast_sensitivity = (blast_pred >= 2).float().mean().item()
            metrics["blast_sensitivity"] = blast_sensitivity
        
        # Normal cell specificity
        normal_mask = (labels < 2)  # Normal classes
        if normal_mask.sum() > 0:
            normal_pred = predictions[normal_mask]
            normal_specificity = (normal_pred < 2).float().mean().item()
            metrics["normal_specificity"] = normal_specificity
        
        return metrics
    
    def compute_confusion_matrix(self, outputs: torch.Tensor, labels: torch.Tensor) -> np.ndarray:
        """Compute confusion matrix"""
        
        predictions = torch.argmax(outputs, dim=1)
        
        # Manual confusion matrix calculation
        num_classes = outputs.shape[1]
        cm = np.zeros((num_classes, num_classes))
        
        for true_class in range(num_classes):
            true_mask = (labels == true_class)
            if true_mask.sum() > 0:
                pred_for_true = predictions[true_mask]
                for pred_class in range(num_classes):
                    cm[true_class, pred_class] = (pred_for_true == pred_class).sum().item()
        
        return cm

class TrainingMonitor:
    """Monitor training progress with clinical validation"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logs_path = Path(config["project"]["logs_path"])
        self.logs_path.mkdir(exist_ok=True)
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.logs_path / 'training.log'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        
        # Training history
        self.history = {
            "train_loss": [],
            "val_loss": [],
            "train_metrics": [],
            "val_metrics": [],
            "clinical_metrics": []
        }
        
        # Early stopping
        self.best_val_f1 = 0
        self.patience_counter = 0
        self.early_stopping_patience = config["training"]["training"]["early_stopping"]["patience"]
    
    def log_epoch(self, epoch: int, train_loss: float, val_loss: float, 
                  train_metrics: Dict, val_metrics: Dict, clinical_metrics: Dict):
        """Log epoch results"""
        
        # Update history
        self.history["train_loss"].append(train_loss)
        self.history["val_loss"].append(val_loss)
        self.history["train_metrics"].append(train_metrics)
        self.history["val_metrics"].append(val_metrics)
        self.history["clinical_metrics"].append(clinical_metrics)
        
        # Log to console
        self.logger.info(
            f"Epoch {epoch}: Train Loss={train_loss:.4f}, Val Loss={val_loss:.4f}, "
            f"Val F1={val_metrics['f1_score']:.4f}, APL Sens={clinical_metrics.get('apl_sensitivity', 0):.4f}"
        )
        
        # Check early stopping
        current_val_f1 = val_metrics['f1_score']
        if current_val_f1 > self.best_val_f1:
            self.best_val_f1 = current_val_f1
            self.patience_counter = 0
        else:
            self.patience_counter += 1
        
        # Save checkpoint
        if epoch % 10 == 0:  # Save every 10 epochs
            self.save_checkpoint(epoch, train_loss, val_loss, train_metrics, val_metrics)
    
    def save_checkpoint(self, epoch: int, train_loss: float, val_loss: float,
                       train_metrics: Dict, val_metrics: Dict):
        """Save training checkpoint"""
        
        checkpoint = {
            "epoch": epoch,
            "train_loss": train_loss,
            "val_loss": val_loss,
            "train_metrics": train_metrics,
            "val_metrics": val_metrics,
            "history": self.history,
            "best_val_f1": self.best_val_f1,
            "timestamp": datetime.now().isoformat()
        }
        
        checkpoint_path = self.logs_path / f"checkpoint_epoch_{epoch}.json"
        with open(checkpoint_path, 'w') as f:
            json.dump(checkpoint, f, indent=2, default=str)
        
        self.logger.info(f"Checkpoint saved: {checkpoint_path}")
    
    def should_stop_early(self) -> bool:
        """Check if training should stop early"""
        return self.patience_counter >= self.early_stopping_patience
    
    def plot_training_curves(self, save_path: Optional[str] = None):
        """Plot training curves"""
        
        if save_path is None:
            save_path = self.logs_path / "training_curves.png"
        
        epochs = range(1, len(self.history["train_loss"]) + 1)
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Loss curves
        axes[0, 0].plot(epochs, self.history["train_loss"], label='Train Loss')
        axes[0, 0].plot(epochs, self.history["val_loss"], label='Val Loss')
        axes[0, 0].set_title('Training and Validation Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # F1 Score
        train_f1 = [m['f1_score'] for m in self.history["train_metrics"]]
        val_f1 = [m['f1_score'] for m in self.history["val_metrics"]]
        axes[0, 1].plot(epochs, train_f1, label='Train F1')
        axes[0, 1].plot(epochs, val_f1, label='Val F1')
        axes[0, 1].set_title('F1 Score')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('F1 Score')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # Clinical metrics
        apl_sens = [m.get('apl_sensitivity', 0) for m in self.history["clinical_metrics"]]
        blast_sens = [m.get('blast_sensitivity', 0) for m in self.history["clinical_metrics"]]
        normal_spec = [m.get('normal_specificity', 0) for m in self.history["clinical_metrics"]]
        
        axes[1, 0].plot(epochs, apl_sens, label='APL Sensitivity', linewidth=2)
        axes[1, 0].plot(epochs, blast_sens, label='Blast Sensitivity', linewidth=2)
        axes[1, 0].plot(epochs, normal_spec, label='Normal Specificity', linewidth=2)
        axes[1, 0].set_title('Clinical Priority Metrics')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Metric Score')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        # Accuracy
        train_acc = [m['accuracy'] for m in self.history["train_metrics"]]
        val_acc = [m['accuracy'] for m in self.history["val_metrics"]]
        axes[1, 1].plot(epochs, train_acc, label='Train Accuracy')
        axes[1, 1].plot(epochs, val_acc, label='Val Accuracy')
        axes[1, 1].set_title('Accuracy')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Accuracy')
        axes[1, 1].legend()
        axes[1, 1].grid(True)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        self.logger.info(f"Training curves saved: {save_path}")

class HematologyTrainer:
    """Main trainer class for hematological cell classification"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.device = torch.device(
            f"cuda:{config['project']['gpu_id']}" if config['project']['device'] == 'cuda' and config['project']['gpu_id'] is not None 
            else "cuda" if torch.cuda.is_available() 
            else "cpu"
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Using device: {self.device}")
        
        # Initialize components
        self.data_loader = HematologyDataLoader(config)
        self.clinical_metrics = ClinicalMetrics(config["clinical_priorities"])
        self.monitor = TrainingMonitor(config)
        
        # Model setup
        self.model = None
        self.optimizer = None
        self.scheduler = None
        self.criterion = None
        
        # Set random seed for reproducibility
        set_determinism(seed=config["project"]["random_seed"])
    
    def setup_model(self, model_name: str = "DenseNet121", num_classes: int = 5):
        """Setup model, optimizer, and loss function"""
        
        self.logger.info(f"Setting up model: {model_name}")
        
        # Create model
        self.model = create_model(model_name, num_classes=num_classes)
        self.model.to(self.device)
        
        # Get training configuration
        training_config = self.config["training"]["training"]
        optimizer_config = self.config["training"]["optimizer"]
        
        # Setup optimizer
        if optimizer_config["name"] == "AdamW":
            self.optimizer = optim.AdamW(
                self.model.parameters(),
                lr=optimizer_config["learning_rate"],
                weight_decay=optimizer_config["weight_decay"],
                betas=optimizer_config["betas"],
                eps=optimizer_config["eps"]
            )
        elif optimizer_config["name"] == "Adam":
            self.optimizer = optim.Adam(
                self.model.parameters(),
                lr=optimizer_config["learning_rate"],
                weight_decay=optimizer_config["weight_decay"]
            )
        
        # Setup learning rate scheduler
        lr_config = self.config["training"]["lr_scheduler"]
        if lr_config["name"] == "CosineAnnealingLR":
            self.scheduler = optim.lr_scheduler.CosineAnnealingLR(
                self.optimizer,
                T_max=lr_config["T_max"],
                eta_min=lr_config["eta_min"]
            )
        elif lr_config["name"] == "StepLR":
            self.scheduler = optim.lr_scheduler.StepLR(
                self.optimizer,
                step_size=lr_config.get("step_size", 30),
                gamma=lr_config.get("gamma", 0.1)
            )
        
        # Setup loss function
        loss_config = self.config["training"]["loss_function"]
        if loss_config["name"] == "FocalLoss":
            self.criterion = FocalLossCustom(
                alpha=loss_config["alpha"],
                gamma=loss_config["gamma"],
                reduction=loss_config["reduction"]
            )
        elif loss_config["name"] == "CrossEntropyLoss":
            self.criterion = nn.CrossEntropyLoss()
        
        self.logger.info("Model setup completed")
    
    def train_epoch(self, train_loader: DataLoader) -> Tuple[float, Dict]:
        """Train for one epoch"""
        
        self.model.train()
        total_loss = 0.0
        all_outputs = []
        all_labels = []
        
        for batch_idx, batch_data in enumerate(train_loader):
            
            inputs = batch_data["image"].to(self.device)
            labels = batch_data["label"].to(self.device)
            
            # Forward pass
            self.optimizer.zero_grad()
            outputs = self.model(inputs)
            loss = self.criterion(outputs, labels)
            
            # Backward pass
            loss.backward()
            
            # Gradient clipping
            if self.config["training"]["training"]["gradient_clipping"]["enabled"]:
                torch.nn.utils.clip_grad_norm_(
                    self.model.parameters(),
                    max_norm=self.config["training"]["training"]["gradient_clipping"]["max_norm"]
                )
            
            self.optimizer.step()
            
            total_loss += loss.item()
            all_outputs.append(outputs.detach().cpu())
            all_labels.append(labels.detach().cpu())
            
            # Log batch progress
            if batch_idx % 10 == 0:
                self.logger.info(
                    f"Batch {batch_idx}/{len(train_loader)}, Loss: {loss.item():.4f}"
                )
        
        # Compute epoch metrics
        all_outputs = torch.cat(all_outputs, dim=0)
        all_labels = torch.cat(all_labels, dim=0)
        
        metrics = self.clinical_metrics.compute_metrics(all_outputs, all_labels)
        avg_loss = total_loss / len(train_loader)
        
        return avg_loss, metrics
    
    def validate_epoch(self, val_loader: DataLoader) -> Tuple[float, Dict]:
        """Validate for one epoch"""
        
        self.model.eval()
        total_loss = 0.0
        all_outputs = []
        all_labels = []
        
        with torch.no_grad():
            for batch_data in val_loader:
                
                inputs = batch_data["image"].to(self.device)
                labels = batch_data["label"].to(self.device)
                
                outputs = self.model(inputs)
                loss = self.criterion(outputs, labels)
                
                total_loss += loss.item()
                all_outputs.append(outputs.cpu())
                all_labels.append(labels.cpu())
        
        # Compute epoch metrics
        all_outputs = torch.cat(all_outputs, dim=0)
        all_labels = torch.cat(all_labels, dim=0)
        
        metrics = self.clinical_metrics.compute_metrics(all_outputs, all_labels)
        avg_loss = total_loss / len(val_loader)
        
        return avg_loss, metrics
    
    def train(self, num_epochs: int, model_name: str = "DenseNet121") -> Dict:
        """Main training loop"""
        
        self.logger.info("Starting training")
        self.logger.info(f"Number of epochs: {num_epochs}")
        
        # Setup model
        num_classes = 5  # Normal lymphocyte, monocyte, myeloblast, lymphoblast, APL
        self.setup_model(model_name, num_classes)
        
        # Create sample dataset structure
        metadata = self.data_loader.create_sample_dataset_structure()
        splits_data = self.data_loader.prepare_dataset_splits(metadata)
        
        # Validate data
        if not self.data_loader.validate_data():
            raise ValueError("Dataset validation failed")
        
        # Create data loaders
        dataloaders = self.data_loader.create_data_loaders()
        train_loader = dataloaders["train"]
        val_loader = dataloaders["val"]
        
        self.logger.info(f"Training samples: {len(train_loader)}")
        self.logger.info(f"Validation samples: {len(val_loader)}")
        
        # Training loop
        for epoch in range(1, num_epochs + 1):
            
            self.logger.info(f"Epoch {epoch}/{num_epochs}")
            
            # Train
            train_loss, train_metrics = self.train_epoch(train_loader)
            
            # Validate
            val_loss, val_metrics = self.validate_epoch(val_loader)
            
            # Clinical metrics (using validation metrics for now)
            clinical_metrics = val_metrics
            
            # Update learning rate
            if self.scheduler is not None:
                self.scheduler.step()
            
            # Log epoch
            self.monitor.log_epoch(epoch, train_loss, val_loss, train_metrics, val_metrics, clinical_metrics)
            
            # Early stopping check
            if self.monitor.should_stop_early():
                self.logger.info("Early stopping triggered")
                break
        
        # Save final model
        self.save_model(epoch, train_loss, val_loss, train_metrics, val_metrics)
        
        # Plot training curves
        self.monitor.plot_training_curves()
        
        training_summary = {
            "final_epoch": epoch,
            "final_train_loss": train_loss,
            "final_val_loss": val_loss,
            "final_metrics": val_metrics,
            "training_history": self.monitor.history,
            "model_path": self.config["project"]["models_path"] / "trained" / "final_model.pth"
        }
        
        self.logger.info("Training completed successfully")
        return training_summary
    
    def save_model(self, epoch: int, train_loss: float, val_loss: float,
                   train_metrics: Dict, val_metrics: Dict):
        """Save trained model"""
        
        model_path = Path(self.config["project"]["models_path"]) / "trained"
        model_path.mkdir(exist_ok=True)
        
        # Save model checkpoint
        checkpoint = {
            "epoch": epoch,
            "model_state_dict": self.model.state_dict(),
            "optimizer_state_dict": self.optimizer.state_dict(),
            "train_loss": train_loss,
            "val_loss": val_loss,
            "train_metrics": train_metrics,
            "val_metrics": val_metrics,
            "model_config": {
                "model_name": type(self.model).__name__,
                "num_classes": 5,
                "device": str(self.device)
            }
        }
        
        torch.save(checkpoint, model_path / "final_model.pth")
        self.logger.info(f"Model saved: {model_path / 'final_model.pth'}")
        
        # Save training summary
        summary = {
            "training_completed": datetime.now().isoformat(),
            "final_metrics": val_metrics,
            "clinical_priorities_met": self._check_clinical_priorities(val_metrics),
            "recommendations": self._generate_training_recommendations(val_metrics)
        }
        
        with open(model_path / "training_summary.json", 'w') as f:
            json.dump(summary, f, indent=2, default=str)
    
    def _check_clinical_priorities(self, metrics: Dict) -> Dict:
        """Check if clinical priorities are met"""
        
        priorities = self.config["clinical_priorities"]
        met_priorities = {}
        
        for priority, target in priorities.items():
            if priority in metrics:
                actual = metrics[priority]
                met = actual >= target
                met_priorities[priority] = {
                    "target": target,
                    "actual": actual,
                    "met": met
                }
        
        return met_priorities
    
    def _generate_training_recommendations(self, metrics: Dict) -> List[str]:
        """Generate recommendations based on training results"""
        
        recommendations = []
        
        # APL sensitivity check
        if metrics.get("apl_sensitivity", 0) < 0.95:
            recommendations.append(
                "APL sensitivity is below 95% - consider collecting more APL training samples"
            )
        
        # Blast sensitivity check
        if metrics.get("blast_sensitivity", 0) < 0.90:
            recommendations.append(
                "Blast sensitivity needs improvement - increase blast cell training data"
            )
        
        # Overall accuracy check
        if metrics.get("f1_score", 0) < 0.80:
            recommendations.append(
                "Overall F1 score below 80% - consider model architecture changes"
            )
        
        if not recommendations:
            recommendations.append("All clinical priorities met successfully!")
        
        return recommendations

def main():
    """Main training function"""
    
    print("🏥 MONAI Hematology Training Pipeline")
    print("=" * 50)
    
    # Load configuration
    config = get_complete_config()
    
    # Initialize trainer
    trainer = HematologyTrainer(config)
    
    # Run training
    training_summary = trainer.train(
        num_epochs=50,  # Reduced for demo
        model_name="DenseNet121"
    )
    
    print("\n✅ Training completed!")
    print(f"📊 Final F1 Score: {training_summary['final_metrics']['f1_score']:.4f}")
    print(f"🏥 APL Sensitivity: {training_summary['final_metrics'].get('apl_sensitivity', 0):.4f}")
    print(f"📁 Model saved: {training_summary['model_path']}")

if __name__ == "__main__":
    main()