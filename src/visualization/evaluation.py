"""
Evaluation and Visualization Components for Hematological Cell Classification
Includes Grad-CAM interpretability and clinical decision support
"""

import torch
import torch.nn.functional as F
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report
from typing import Dict, List, Tuple, Optional, Any
import cv2
from PIL import Image
import json
from pathlib import Path

# MONAI imports
from monai.data import DataLoader
# Note: ConfusionMatrix may not be available in all MONAI versions
# Using sklearn.metrics.confusion_matrix instead

# Local imports
from configs.main_config import get_complete_config
from configs.class_mapping import CLASS_MAPPING, CELL_TYPES

class GradCAM:
    """Grad-CAM implementation for model interpretability"""
    
    def __init__(self, model: torch.nn.Module, target_layer_name: str = "features"):
        self.model = model
        self.target_layer_name = target_layer_name
        self.gradients = None
        self.activations = None
        self.hook_handles = []
        
    def save_gradient(self, grad):
        """Hook function to save gradients"""
        self.gradients = grad
        
    def save_activation(self, module, input, output):
        """Hook function to save activations"""
        self.activations = output
        
    def register_hooks(self):
        """Register forward and backward hooks"""
        
        def backward_hook(module, grad_input, grad_output):
            self.save_gradient(grad_output[0])
            
        def forward_hook(module, input, output):
            self.save_activation(module, input, output)
        
        # Find target layer
        target_layer = None
        for name, module in self.model.named_modules():
            if self.target_layer_name in name or name.endswith(self.target_layer_name):
                target_layer = module
                break
        
        if target_layer is None:
            # Use the last convolutional layer
            for name, module in reversed(list(self.model.named_modules())):
                if isinstance(module, torch.nn.Conv2d):
                    target_layer = module
                    break
        
        if target_layer is not None:
            # Register hooks
            forward_handle = target_layer.register_forward_hook(self.save_activation)
            backward_handle = target_layer.register_backward_hook(backward_hook)
            
            self.hook_handles.extend([forward_handle, backward_handle])
        
        return target_layer
    
    def remove_hooks(self):
        """Remove registered hooks"""
        for handle in self.hook_handles:
            handle.remove()
        self.hook_handles = []
    
    def generate_cam(self, input_image: torch.Tensor, target_class: Optional[int] = None) -> np.ndarray:
        """Generate Grad-CAM visualization"""
        
        # Register hooks
        target_layer = self.register_hooks()
        
        # Forward pass
        self.model.eval()
        output = self.model(input_image)
        
        # Choose target class
        if target_class is None:
            target_class = output.argmax(dim=1).item()
        
        # Backward pass
        self.model.zero_grad()
        output[0, target_class].backward()
        
        # Get gradients and activations
        gradients = self.gradients[0]  # Remove batch dimension
        activations = self.activations[0]  # Remove batch dimension
        
        # Global average pooling of gradients
        weights = torch.mean(gradients, dim=(1, 2))
        
        # Weighted combination of activation maps
        cam = torch.zeros(activations.shape[1:], dtype=torch.float32)
        for i, w in enumerate(weights):
            cam += w * activations[i]
        
        # Apply ReLU
        cam = F.relu(cam)
        
        # Normalize
        cam = cam - cam.min()
        if cam.max() > 0:
            cam = cam / cam.max()
        
        # Resize to input image size
        cam = cam.detach().cpu().numpy()
        
        # Remove hooks
        self.remove_hooks()
        
        return cam

class MedicalVisualizer:
    """Medical-specific visualization tools"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.class_names = list(CLASS_MAPPING["clinical_decision"].values())
        self.output_path = Path(config["project"]["outputs_path"]) / "visualizations"
        self.output_path.mkdir(parents=True, exist_ok=True)
        
        # Clinical color scheme
        self.colors = {
            "normal": "#2E8B57",  # Sea green
            "monitor": "#FF8C00",  # Dark orange
            "leukemia": "#DC143C",  # Crimson
            "apl_emergency": "#8B0000",  # Dark red
            "background": "#F5F5F5"  # Light gray
        }
    
    def plot_confusion_matrix(self, y_true: List[int], y_pred: List[int], 
                            step_name: str, class_names: List[str],
                            save_path: Optional[str] = None) -> str:
        """Plot confusion matrix with clinical context"""
        
        if save_path is None:
            save_path = self.output_path / f"confusion_matrix_{step_name}.png"
        
        # Calculate confusion matrix
        cm = confusion_matrix(y_true, y_pred)
        cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
        
        # Create figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Raw counts
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=class_names, yticklabels=class_names, ax=ax1)
        ax1.set_title(f'{step_name} - Raw Counts')
        ax1.set_xlabel('Predicted')
        ax1.set_ylabel('Actual')
        
        # Normalized percentages
        sns.heatmap(cm_normalized, annot=True, fmt='.2f', cmap='Reds',
                   xticklabels=class_names, yticklabels=class_names, ax=ax2)
        ax2.set_title(f'{step_name} - Normalized')
        ax2.set_xlabel('Predicted')
        ax2.set_ylabel('Actual')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(save_path)
    
    def plot_grad_cam_overlay(self, image: np.ndarray, cam: np.ndarray, 
                            class_name: str, confidence: float,
                            save_path: Optional[str] = None) -> str:
        """Plot Grad-CAM overlay on original image"""
        
        if save_path is None:
            safe_class_name = class_name.replace(" ", "_").replace("/", "_")
            save_path = self.output_path / f"gradcam_{safe_class_name}_conf_{confidence:.2f}.png"
        
        # Resize CAM to match image
        cam_resized = cv2.resize(cam, (image.shape[1], image.shape[0]))
        
        # Create colormap
        heatmap = plt.cm.get_cmap('jet')(cam_resized)
        heatmap = np.delete(heatmap, 3, axis=2)  # Remove alpha channel
        
        # Overlay on original image
        overlay = 0.4 * heatmap + 0.6 * image / 255.0
        overlay = np.clip(overlay, 0, 1)
        
        # Create figure
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        # Original image
        axes[0].imshow(image)
        axes[0].set_title('Original Image')
        axes[0].axis('off')
        
        # Heatmap
        axes[1].imshow(cam_resized, cmap='jet')
        axes[1].set_title('Grad-CAM Heatmap')
        axes[1].axis('off')
        
        # Overlay
        axes[2].imshow(overlay)
        axes[2].set_title(f'{class_name}\nConfidence: {confidence:.3f}')
        axes[2].axis('off')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(save_path)
    
    def create_clinical_dashboard(self, pipeline_results: Dict, 
                                save_path: Optional[str] = None) -> str:
        """Create clinical decision support dashboard"""
        
        if save_path is None:
            save_path = self.output_path / "clinical_dashboard.png"
        
        # Create figure with subplots
        fig = plt.figure(figsize=(20, 12))
        gs = fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        
        # Title
        fig.suptitle('Hematological Cell Classification - Clinical Dashboard', 
                    fontsize=20, fontweight='bold')
        
        # Step 1: Overall Assessment (top left)
        ax1 = fig.add_subplot(gs[0, 0])
        clinical_decision = pipeline_results.get("clinical_decision", {})
        assessment = clinical_decision.get("overall_assessment", "Unknown")
        priority = clinical_decision.get("clinical_priority", "routine")
        
        # Color based on priority
        color_map = {
            "routine": self.colors["normal"],
            "high": self.colors["monitor"], 
            "urgent": self.colors["leukemia"],
            "EMERGENCY": self.colors["apl_emergency"]
        }
        color = color_map.get(priority, self.colors["normal"])
        
        ax1.text(0.5, 0.7, assessment, ha='center', va='center', 
                fontsize=16, fontweight='bold', color=color)
        ax1.text(0.5, 0.3, f"Priority: {priority.upper()}", ha='center', va='center',
                fontsize=12, color=color)
        ax1.set_xlim(0, 1)
        ax1.set_ylim(0, 1)
        ax1.axis('off')
        
        # Step 2: WBC Count (top center)
        ax2 = fig.add_subplot(gs[0, 1])
        step1_results = pipeline_results.get("steps", {}).get("step1", {})
        wbc_count = step1_results.get("wbc_count", 0)
        
        ax2.bar(['WBCs'], [wbc_count], color=self.colors["normal"])
        ax2.set_title('White Blood Cell Count')
        ax2.set_ylabel('Count')
        
        # Step 3: Cell Type Distribution (top right)
        ax3 = fig.add_subplot(gs[0, 2:])
        step3_results = pipeline_results.get("steps", {}).get("step3", {})
        blast_count = step3_results.get("blast_count", 0)
        normal_count = step3_results.get("normal_count", 0)
        
        if blast_count > 0 or normal_count > 0:
            cell_types = ['Normal', 'Blast']
            counts = [normal_count, blast_count]
            colors = [self.colors["normal"], self.colors["apl_emergency"]]
            
            bars = ax3.bar(cell_types, counts, color=colors)
            ax3.set_title('Cell Type Distribution')
            ax3.set_ylabel('Count')
            
            # Add count labels on bars
            for bar, count in zip(bars, counts):
                ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                        str(count), ha='center', va='bottom')
        
        # Step 4: Confidence Scores (middle row)
        ax4 = fig.add_subplot(gs[1, :2])
        ax4.axis('off')
        
        # Display classification results with confidence
        results_text = "Classification Results:\n\n"
        for step_name, step_results in pipeline_results.get("steps", {}).items():
            if "classification" in step_results:
                for result in step_results["classification"]:
                    cell_type = result.get("cell_type", "Unknown")
                    confidence = result.get("confidence", 0)
                    results_text += f"• {cell_type}: {confidence:.3f}\n"
        
        ax4.text(0.05, 0.95, results_text, transform=ax4.transAxes, 
                fontsize=10, verticalalignment='top')
        
        # Step 5: Clinical Actions (middle right)
        ax5 = fig.add_subplot(gs[1, 2:])
        ax5.axis('off')
        
        actions_text = "Recommended Actions:\n\n"
        for action in clinical_decision.get("recommended_actions", []):
            actions_text += f"• {action}\n"
        
        # Highlight emergency actions
        for alert in clinical_decision.get("urgent_alerts", []):
            actions_text += f"\n🚨 {alert}\n"
        
        color = self.colors["apl_emergency"] if "APL" in assessment else self.colors["normal"]
        ax5.text(0.05, 0.95, actions_text, transform=ax5.transAxes,
                fontsize=10, verticalalignment='top', color=color, fontweight='bold')
        
        # Step 6: Pipeline Execution Status (bottom)
        ax6 = fig.add_subplot(gs[2, :])
        
        # Create status table
        status_data = []
        for i, step_config in enumerate(self.config["pipeline"]["steps"], 1):
            step_name = step_config["name"]
            status = "Completed" if f"step{i}" in pipeline_results.get("steps", {}) else "Pending"
            priority = step_config["medical_priority"]
            action = step_config["clinical_action"]
            
            status_data.append([f"Step {i}", step_name, status, priority, action])
        
        # Create table
        table = ax6.table(cellText=status_data,
                         colLabels=['Step', 'Description', 'Status', 'Priority', 'Clinical Action'],
                         cellLoc='left',
                         loc='center',
                         bbox=[0, 0, 1, 1])
        
        table.auto_set_font_size(False)
        table.set_fontsize(8)
        table.scale(1, 1.5)
        
        # Color code the priority column
        for i in range(1, len(status_data) + 1):
            priority_cell = table[(i, 3)]
            priority = priority_cell.get_text().get_text()
            if priority == "emergency":
                priority_cell.set_facecolor(self.colors["apl_emergency"])
                priority_cell.set_text_props(weight='bold', color='white')
            elif priority == "critical":
                priority_cell.set_facecolor(self.colors["leukemia"])
                priority_cell.set_text_props(weight='bold', color='white')
            elif priority == "high":
                priority_cell.set_facecolor(self.colors["monitor"])
            else:
                priority_cell.set_facecolor(self.colors["normal"])
        
        ax6.set_title('Pipeline Execution Status', fontweight='bold')
        ax6.axis('off')
        
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(save_path)
    
    def plot_roc_curves(self, y_true: List[int], y_pred_proba: List[List[float]],
                       class_names: List[str], save_path: Optional[str] = None) -> str:
        """Plot ROC curves for multi-class classification"""
        
        if save_path is None:
            save_path = self.output_path / "roc_curves.png"
        
        from sklearn.metrics import roc_curve, auc
        from sklearn.preprocessing import label_binarize
        
        n_classes = len(class_names)
        
        # Binarize the output
        y_bin = label_binarize(y_true, classes=range(n_classes))
        
        # Compute ROC curve and ROC area for each class
        fpr = dict()
        tpr = dict()
        roc_auc = dict()
        
        plt.figure(figsize=(10, 8))
        
        for i in range(n_classes):
            fpr[i], tpr[i], _ = roc_curve(y_bin[:, i], np.array(y_pred_proba)[:, i])
            roc_auc[i] = auc(fpr[i], tpr[i])
            
            plt.plot(fpr[i], tpr[i], 
                    label=f'{class_names[i]} (AUC = {roc_auc[i]:.2f})')
        
        # Plot diagonal line
        plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier')
        
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curves - Hematological Cell Classification')
        plt.legend(loc="lower right")
        plt.grid(True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(save_path)
    
    def create_ap_alert_visualization(self, apl_results: List[Dict],
                                    save_path: Optional[str] = None) -> str:
        """Create APL detection alert visualization"""
        
        if save_path is None:
            save_path = self.output_path / "apl_alert.png"
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('AP PROMYELOCYTIC LEUKEMIA DETECTION ALERT', 
                    fontsize=20, fontweight='bold', color=self.colors["apl_emergency"])
        
        # Alert header
        axes[0, 0].text(0.5, 0.5, 
                       '🚨 IMMEDIATE ACTION REQUIRED 🚨\n\n'
                       'AP PROMYELOCYTIC LEUKEMIA DETECTED\n'
                       'START ATRA/ATO TREATMENT NOW',
                       ha='center', va='center', fontsize=16, fontweight='bold',
                       color=self.colors["apl_emergency"])
        axes[0, 0].set_xlim(0, 1)
        axes[0, 0].set_ylim(0, 1)
        axes[0, 0].axis('off')
        
        # Detection details
        axes[0, 1].text(0.1, 0.9, 'Detection Details:', fontsize=14, fontweight='bold')
        
        total_ap = len([r for r in apl_results if r.get("is_apl", False)])
        total_myelo = len(apl_results)
        
        detail_text = f"""
APL Cells Detected: {total_ap}
Total Myeloblasts: {total_myelo}
APL Percentage: {(total_ap/total_myelo)*100 if total_myelo > 0 else 0:.1f}%

Morphological Features:
• Auer Rods Detected: {any(r.get("apl_features", {}).get("auer_rods_detected", False) for r in apl_results)}
• High Granule Density: {any(r.get("apl_features", {}).get("granule_density", 0) > 0.7 for r in apl_results)}
• Characteristic Cell Shape: {any(r.get("apl_features", {}).get("cell_shape_score", 0) > 0.5 for r in apl_results)}
        """
        
        axes[0, 1].text(0.1, 0.7, detail_text, fontsize=10, va='top')
        axes[0, 1].set_xlim(0, 1)
        axes[0, 1].set_ylim(0, 1)
        axes[0, 1].axis('off')
        
        # Treatment protocol
        axes[1, 0].text(0.1, 0.9, 'Treatment Protocol:', fontsize=14, fontweight='bold')
        
        treatment_text = """
IMMEDIATE ACTIONS:

1. Contact Hematologist IMMEDIATELY
2. Start ATRA (All-trans Retinoic Acid) 
3. Start ATO (Arsenic Trioxide) if available
4. Monitor for DIC development
5. Prepare for bleeding complications

CRITICAL TIMING:
- Treatment must start within 24 hours
- Each hour delay increases mortality risk
- Contact on-call hematologist NOW
        """
        
        axes[1, 0].text(0.1, 0.7, treatment_text, fontsize=10, va='top',
                       color=self.colors["apl_emergency"])
        axes[1, 0].set_xlim(0, 1)
        axes[1, 0].set_ylim(0, 1)
        axes[1, 0].axis('off')
        
        # Confidence scores
        axes[1, 1].text(0.1, 0.9, 'Detection Confidence:', fontsize=14, fontweight='bold')
        
        confidence_text = ""
        for i, result in enumerate(apl_results):
            if result.get("is_apl", False):
                confidence = result.get("confidence", 0)
                confidence_text += f"APL Cell {i+1}: {confidence:.3f}\n"
        
        if not confidence_text:
            confidence_text = "No APL cells detected"
        
        axes[1, 1].text(0.1, 0.7, confidence_text, fontsize=10, va='top')
        axes[1, 1].set_xlim(0, 1)
        axes[1, 1].set_ylim(0, 1)
        axes[1, 1].axis('off')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return str(save_path)

class ModelEvaluator:
    """Comprehensive model evaluation with clinical context"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.visualizer = MedicalVisualizer(config)
        
    def evaluate_model(self, model: torch.nn.Module, test_loader: DataLoader,
                      class_names: List[str]) -> Dict:
        """Comprehensive model evaluation"""
        
        model.eval()
        all_predictions = []
        all_probabilities = []
        all_labels = []
        
        with torch.no_grad():
            for batch_data in test_loader:
                inputs = batch_data["image"]
                labels = batch_data["label"]
                
                outputs = model(inputs)
                probabilities = F.softmax(outputs, dim=1)
                predictions = torch.argmax(outputs, dim=1)
                
                all_predictions.extend(predictions.cpu().numpy())
                all_probabilities.extend(probabilities.cpu().numpy())
                all_labels.extend(labels.cpu().numpy())
        
        # Convert to numpy arrays
        all_predictions = np.array(all_predictions)
        all_probabilities = np.array(all_probabilities)
        all_labels = np.array(all_labels)
        
        # Generate comprehensive evaluation
        evaluation_results = {
            "basic_metrics": self._compute_basic_metrics(all_predictions, all_labels, class_names),
            "clinical_metrics": self._compute_clinical_metrics(all_predictions, all_labels),
            "confusion_matrix": self._create_confusion_matrix(all_predictions, all_labels, class_names),
            "classification_report": self._generate_classification_report(all_predictions, all_labels, class_names),
            "visualizations": self._create_evaluation_visualizations(all_predictions, all_probabilities, all_labels, class_names)
        }
        
        return evaluation_results
    
    def _compute_basic_metrics(self, y_pred: np.ndarray, y_true: np.ndarray, 
                             class_names: List[str]) -> Dict:
        """Compute basic classification metrics"""
        
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
        
        metrics = {
            "accuracy": accuracy_score(y_true, y_pred),
            "precision_macro": precision_score(y_true, y_pred, average='macro'),
            "recall_macro": recall_score(y_true, y_pred, average='macro'),
            "f1_macro": f1_score(y_true, y_pred, average='macro'),
            "precision_weighted": precision_score(y_true, y_pred, average='weighted'),
            "recall_weighted": recall_score(y_true, y_pred, average='weighted'),
            "f1_weighted": f1_score(y_true, y_pred, average='weighted')
        }
        
        return metrics
    
    def _compute_clinical_metrics(self, y_pred: np.ndarray, y_true: np.ndarray) -> Dict:
        """Compute clinical priority metrics"""
        
        clinical_metrics = {}
        
        # APL sensitivity (most critical)
        apl_mask = (y_true == 4)  # APL class
        if apl_mask.sum() > 0:
            apl_pred = y_pred[apl_mask]
            apl_sensitivity = (apl_pred == 4).mean()
            clinical_metrics["apl_sensitivity"] = apl_sensitivity
        
        # Blast sensitivity (high priority)
        blast_mask = (y_true >= 2)  # Blast classes
        if blast_mask.sum() > 0:
            blast_pred = y_pred[blast_mask]
            blast_sensitivity = (blast_pred >= 2).mean()
            clinical_metrics["blast_sensitivity"] = blast_sensitivity
        
        # Normal cell specificity
        normal_mask = (y_true < 2)  # Normal classes
        if normal_mask.sum() > 0:
            normal_pred = y_pred[normal_mask]
            normal_specificity = (normal_pred < 2).mean()
            clinical_metrics["normal_specificity"] = normal_specificity
        
        return clinical_metrics
    
    def _create_confusion_matrix(self, y_pred: np.ndarray, y_true: np.ndarray,
                                class_names: List[str]) -> Dict:
        """Create confusion matrix and plot"""
        
        cm = confusion_matrix(y_true, y_pred)
        
        # Plot confusion matrix
        cm_plot_path = self.visualizer.plot_confusion_matrix(
            y_true, y_pred, "final_classification", class_names
        )
        
        return {
            "matrix": cm.tolist(),
            "plot_path": cm_plot_path,
            "class_names": class_names
        }
    
    def _generate_classification_report(self, y_pred: np.ndarray, y_true: np.ndarray,
                                      class_names: List[str]) -> str:
        """Generate detailed classification report"""
        
        report = classification_report(y_true, y_pred, target_names=class_names)
        return report
    
    def _create_evaluation_visualizations(self, y_pred: np.ndarray, y_proba: np.ndarray,
                                        y_true: np.ndarray, class_names: List[str]) -> Dict:
        """Create evaluation visualizations"""
        
        visualizations = {}
        
        # ROC curves
        roc_path = self.visualizer.plot_roc_curves(y_true, y_proba, class_names)
        visualizations["roc_curves"] = roc_path
        
        return visualizations

def main():
    """Demonstration of evaluation and visualization components"""
    
    print("📊 MONAI Hematology Evaluation & Visualization")
    print("=" * 60)
    
    # Load configuration
    config = get_complete_config()
    
    # Initialize components
    evaluator = ModelEvaluator(config)
    visualizer = MedicalVisualizer(config)
    
    print("✅ Evaluation and visualization components initialized")
    print(f"📁 Output directory: {visualizer.output_path}")
    
    # Sample evaluation (would run on actual test data)
    print("\n🔍 Components ready for evaluation:")
    print("   • Grad-CAM interpretability")
    print("   • Confusion matrices")
    print("   • ROC curves")
    print("   • Clinical decision support dashboard")
    print("   • APL detection alerts")

if __name__ == "__main__":
    main()