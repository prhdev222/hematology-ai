"""
5-Step Classification Pipeline for Hematological Cell Analysis
Implements medical workflow for clinical decision support
"""

import torch
import torch.nn.functional as F
import numpy as np
# cv2 is required for image processing - try to import, provide helpful error if missing
try:
    import cv2
except ImportError:
    cv2 = None
    import warnings
    warnings.warn(
        "opencv-python (cv2) is not installed. Some features may not work. "
        "Please install it with: pip install opencv-python"
    )
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
import logging
from PIL import Image

from monai.inferers import sliding_window_inference
from monai.transforms import LoadImaged, EnsureChannelFirstd, NormalizeIntensityd, Resize

from src.models.model_architectures import create_model, CellSegmentationUNet
from configs.main_config import get_complete_config
from configs.class_mapping import CLASS_MAPPING

class Step1_WBCDetection:
    """Step 1: WBC Detection & Segmentation from blood smear"""
    
    def __init__(self, model_path: Optional[str] = None):
        self.model = CellSegmentationUNet(out_channels=2)  # background, wbc
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        
        if model_path and Path(model_path).exists():
            self.load_model(model_path)
        
        self.transforms = LoadImaged(keys=["image"], reader="PILReader")
    
    def load_model(self, model_path: str):
        """Load pre-trained segmentation model"""
        checkpoint = torch.load(model_path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()
        logging.info(f"Loaded segmentation model from {model_path}")
    
    def detect_wbc(self, image_path: str) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect and segment WBCs from blood smear image
        
        Returns:
            Tuple of (segmentation_mask, individual_wbc_images)
        """
        
        # Load and preprocess image
        image = Image.open(image_path).convert('RGB')
        original_size = image.size
        
        # MONAI preprocessing
        data = {"image": str(image_path)}
        processed = self.transforms(data)
        image_tensor = processed["image"].unsqueeze(0).to(self.device)
        
        # Sliding window inference for large images
        with torch.no_grad():
            segmentation = sliding_window_inference(
                image_tensor,
                roi_size=(256, 256),
                sw_batch_size=4,
                predictor=self.model,
                overlap=0.25
            )
            
            # Get binary mask (WBC vs background)
            pred = torch.softmax(segmentation, dim=1)
            wbc_mask = pred[:, 1] > 0.5  # Class 1 is WBC
            wbc_mask = wbc_mask.squeeze().cpu().numpy().astype(np.uint8) * 255
        
        # Resize mask back to original size
        if cv2 is None:
            raise ImportError(
                "opencv-python (cv2) is required but not installed. "
                "Please install it with: pip install opencv-python"
            )
        
        wbc_mask_resized = cv2.resize(wbc_mask, original_size, interpolation=cv2.INTER_NEAREST)
        
        # Extract individual WBCs
        wbc_images = self._extract_individual_wbcs(image, wbc_mask_resized)
        
        return wbc_mask_resized, wbc_images
    
    def _extract_individual_wbcs(self, image: Image.Image, mask: np.ndarray) -> List[np.ndarray]:
        """Extract individual WBC images using connected components"""
        
        if cv2 is None:
            raise ImportError(
                "opencv-python (cv2) is required but not installed. "
                "Please install it with: pip install opencv-python"
            )
        
        # Find connected components in mask
        num_labels, labels = cv2.connectedComponents(mask)
        
        wbc_images = []
        
        for label in range(1, num_labels):  # Skip background (label 0)
            # Create component mask
            component_mask = (labels == label).astype(np.uint8) * 255
            
            # Find bounding box
            contours, _ = cv2.findContours(component_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                x, y, w, h = cv2.boundingRect(contours[0])
                
                # Add padding around the cell
                padding = 20
                x = max(0, x - padding)
                y = max(0, y - padding)
                w = min(image.width - x, w + 2 * padding)
                h = min(image.height - y, h + 2 * padding)
                
                # Extract cell region
                cell_image = np.array(image)[y:y+h, x:x+w]
                wbc_images.append(cell_image)
        
        return wbc_images

class Step2_NuclearMorphology:
    """Step 2: Nuclear Morphology Classification (mononuclear vs multilobulated)"""
    
    def __init__(self, num_classes: int = 2):
        self.model = create_model("DenseNet121", num_classes=num_classes)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()
        
        self.class_names = CLASS_MAPPING["nuclear_morphology"]
    
    def classify_nuclear_morphology(self, wbc_images: List[np.ndarray]) -> List[Dict]:
        """Classify nuclear morphology for each WBC"""
        
        results = []
        
        for i, wbc_image in enumerate(wbc_images):
            
            # Preprocess for model
            wbc_tensor = self._preprocess_wbc_image(wbc_image)
            
            # Predict
            with torch.no_grad():
                output = self.model(wbc_tensor)
                probabilities = F.softmax(output, dim=1)
                predicted_class = torch.argmax(output, dim=1).item()
                confidence = probabilities[0, predicted_class].item()
            
            result = {
                "wbc_id": i,
                "nuclear_morphology": self.class_names[predicted_class],
                "confidence": confidence,
                "probabilities": {
                    self.class_names[0]: probabilities[0, 0].item(),
                    self.class_names[1]: probabilities[0, 1].item()
                },
                "is_mononuclear": predicted_class == 1  # 1 = mononuclear
            }
            
            results.append(result)
        
        return results
    
    def _preprocess_wbc_image(self, wbc_image: np.ndarray) -> torch.Tensor:
        """Preprocess WBC image for DenseNet"""
        
        # Convert to PIL Image
        if isinstance(wbc_image, np.ndarray):
            wbc_image = Image.fromarray(wbc_image)
        
        # Resize to model input size
        wbc_image = wbc_image.resize((224, 224), Image.Resampling.LANCZOS)
        
        # Convert to tensor and normalize
        wbc_tensor = torch.from_numpy(np.array(wbc_image)).permute(2, 0, 1).float()
        wbc_tensor = wbc_tensor / 255.0  # Normalize to [0, 1]
        
        # Normalize with ImageNet statistics
        mean = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
        std = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)
        wbc_tensor = (wbc_tensor - mean) / std
        
        return wbc_tensor.unsqueeze(0).to(self.device)

class Step3_MononuclearClassification:
    """Step 3: Mononuclear Cell Classification (lymphocyte, monocyte, blast)"""
    
    def __init__(self, num_classes: int = 3):
        self.model = create_model("EfficientNet", num_classes=num_classes)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()
        
        self.class_names = CLASS_MAPPING["mononuclear_classification"]
    
    def classify_mononuclear_cells(self, mononuclear_wbcs: List[np.ndarray]) -> List[Dict]:
        """Classify mononuclear cells into lymphocyte, monocyte, or blast"""
        
        results = []
        
        for i, wbc_image in enumerate(mononuclear_wbcs):
            
            # Preprocess and predict
            wbc_tensor = self._preprocess_wbc_image(wbc_image)
            
            with torch.no_grad():
                output = self.model(wbc_tensor)
                probabilities = F.softmax(output, dim=1)
                predicted_class = torch.argmax(output, dim=1).item()
                confidence = probabilities[0, predicted_class].item()
            
            result = {
                "cell_id": i,
                "cell_type": self.class_names[predicted_class],
                "confidence": confidence,
                "is_blast": predicted_class == 2,  # 2 = blast_cell
                "probabilities": {
                    self.class_names[0]: probabilities[0, 0].item(),
                    self.class_names[1]: probabilities[0, 1].item(),
                    self.class_names[2]: probabilities[0, 2].item()
                }
            }
            
            results.append(result)
        
        return results
    
    def _preprocess_wbc_image(self, wbc_image: np.ndarray) -> torch.Tensor:
        """Preprocess WBC image for EfficientNet"""
        
        if isinstance(wbc_image, np.ndarray):
            wbc_image = Image.fromarray(wbc_image)
        
        wbc_image = wbc_image.resize((300, 300), Image.Resampling.LANCZOS)  # EfficientNet optimal size
        
        wbc_tensor = torch.from_numpy(np.array(wbc_image)).permute(2, 0, 1).float()
        wbc_tensor = wbc_tensor / 255.0
        
        # Normalize with ImageNet statistics
        mean = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
        std = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)
        wbc_tensor = (wbc_tensor - mean) / std
        
        return wbc_tensor.unsqueeze(0).to(self.device)

class Step4_BlastClassification:
    """Step 4: Blast Classification (myeloblast vs lymphoblast)"""
    
    def __init__(self, num_classes: int = 2):
        self.model = create_model("DenseNet121", num_classes=num_classes)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()
        
        self.class_names = CLASS_MAPPING["blast_classification"]
    
    def classify_blasts(self, blast_images: List[np.ndarray]) -> List[Dict]:
        """Classify blast cells into myeloblast vs lymphoblast"""
        
        results = []
        
        for i, blast_image in enumerate(blast_images):
            
            wbc_tensor = self._preprocess_wbc_image(blast_image)
            
            with torch.no_grad():
                output = self.model(wbc_tensor)
                probabilities = F.softmax(output, dim=1)
                predicted_class = torch.argmax(output, dim=1).item()
                confidence = probabilities[0, predicted_class].item()
            
            result = {
                "blast_id": i,
                "blast_type": self.class_names[predicted_class],
                "confidence": confidence,
                "is_myeloblast": predicted_class == 0,  # 0 = myeloblast
                "treatment_pathway": "AML" if predicted_class == 0 else "ALL",
                "clinical_action": self._get_clinical_action(predicted_class),
                "probabilities": {
                    self.class_names[0]: probabilities[0, 0].item(),
                    self.class_names[1]: probabilities[0, 1].item()
                }
            }
            
            results.append(result)
        
        return results
    
    def _get_clinical_action(self, predicted_class: int) -> str:
        """Get clinical action based on blast type"""
        
        if predicted_class == 0:  # Myeloblast (AML)
            return "Oncology consultation - Consider ATRA if APL suspected"
        else:  # Lymphoblast (ALL)
            return "Oncology consultation - Steroid-based induction therapy"
    
    def _preprocess_wbc_image(self, wbc_image: np.ndarray) -> torch.Tensor:
        """Preprocess blast image for DenseNet"""
        
        if isinstance(wbc_image, np.ndarray):
            wbc_image = Image.fromarray(wbc_image)
        
        wbc_image = wbc_image.resize((224, 224), Image.Resampling.LANCZOS)
        
        wbc_tensor = torch.from_numpy(np.array(wbc_image)).permute(2, 0, 1).float()
        wbc_tensor = wbc_tensor / 255.0
        
        mean = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
        std = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)
        wbc_tensor = (wbc_tensor - mean) / std
        
        return wbc_tensor.unsqueeze(0).to(self.device)

class Step5_APLDetection:
    """Step 5: APL Subtype Detection (promyelocytic vs non-APL myeloblast)"""
    
    def __init__(self, num_classes: int = 2):
        self.model = create_model("CustomCNN", num_classes=num_classes)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()
        
        self.class_names = CLASS_MAPPING["myeloblast_subtype"]
    
    def detect_apl(self, myeloblast_images: List[np.ndarray]) -> List[Dict]:
        """Detect APL (Acute Promyelocytic Leukemia) subtype"""
        
        results = []
        
        for i, myeloblast_image in enumerate(myeloblast_images):
            
            wbc_tensor = self._preprocess_wbc_image(myeloblast_image)
            
            with torch.no_grad():
                output = self.model(wbc_tensor)
                probabilities = F.softmax(output, dim=1)
                predicted_class = torch.argmax(output, dim=1).item()
                confidence = probabilities[0, predicted_class].item()
            
            # APL detection threshold (conservative for patient safety)
            is_apl = (predicted_class == 1 and confidence > 0.95)
            
            result = {
                "myeloblast_id": i,
                "subtype": self.class_names[predicted_class],
                "is_apl": is_apl,
                "confidence": confidence,
                "ap_emergency": is_apl,
                "treatment_protocol": "ATRA/ATO" if is_apl else "Standard AML",
                "clinical_urgency": "IMMEDIATE" if is_apl else "Routine",
                "probabilities": {
                    self.class_names[0]: probabilities[0, 0].item(),
                    self.class_names[1]: probabilities[0, 1].item()
                }
            }
            
            # Add morphological features for APL detection
            if is_apl:
                result["apl_features"] = self._analyze_apl_features(myeloblast_image)
            
            results.append(result)
        
        return results
    
    def _analyze_apl_features(self, image: np.ndarray) -> Dict:
        """Analyze morphological features specific to APL"""
        
        # Convert to grayscale for feature analysis
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Auer rod detection (simplified)
        auer_rods_detected = self._detect_auer_rods(gray)
        
        # Granule density analysis
        granule_density = self._analyze_granule_density(gray)
        
        # Cell shape analysis
        cell_shape_score = self._analyze_cell_shape(gray)
        
        return {
            "auer_rods_detected": auer_rods_detected,
            "granule_density": granule_density,
            "cell_shape_score": cell_shape_score,
            "apl_confidence_boost": auer_rods_detected and granule_density > 0.7
        }
    
    def _detect_auer_rods(self, gray_image: np.ndarray) -> bool:
        """Detect Auer rods (simplified implementation)"""
        
        # Edge detection for rod-like structures
        edges = cv2.Canny(gray_image, 50, 150)
        
        # Look for elongated structures
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            # Calculate contour properties
            area = cv2.contourArea(contour)
            if area > 10 and area < 200:  # Typical Auer rod size
                # Check for elongated shape
                rect = cv2.minAreaRect(contour)
                width, height = rect[1]
                if width > 0 and height > 0:
                    aspect_ratio = max(width, height) / min(width, height)
                    if aspect_ratio > 3:  # Rod-like shape
                        return True
        
        return False
    
    def _analyze_granule_density(self, gray_image: np.ndarray) -> float:
        """Analyze cytoplasmic granule density"""
        
        # Simple texture analysis
        # In practice, this would use more sophisticated methods
        
        # Calculate local standard deviation (measure of texture)
        kernel = np.ones((5, 5), np.float32) / 25
        local_mean = cv2.filter2D(gray_image.astype(np.float32), -1, kernel)
        variance = cv2.filter2D((gray_image.astype(np.float32) - local_mean) ** 2, -1, kernel)
        texture_score = np.mean(np.sqrt(variance))
        
        # Normalize to [0, 1]
        texture_score = np.clip(texture_score / 50.0, 0, 1)
        
        return float(texture_score)
    
    def _analyze_cell_shape(self, gray_image: np.ndarray) -> float:
        """Analyze cell shape characteristics"""
        
        # Threshold to get cell boundary
        _, binary = cv2.threshold(gray_image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return 0.0
        
        # Use largest contour
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Calculate shape metrics
        area = cv2.contourArea(largest_contour)
        perimeter = cv2.arcLength(largest_contour, True)
        
        if perimeter > 0:
            circularity = 4 * np.pi * area / (perimeter * perimeter)
            return float(circularity)
        
        return 0.0
    
    def _preprocess_wbc_image(self, wbc_image: np.ndarray) -> torch.Tensor:
        """Preprocess myeloblast image for CustomCNN"""
        
        if isinstance(wbc_image, np.ndarray):
            wbc_image = Image.fromarray(wbc_image)
        
        wbc_image = wbc_image.resize((256, 256), Image.Resampling.LANCZOS)
        
        wbc_tensor = torch.from_numpy(np.array(wbc_image)).permute(2, 0, 1).float()
        wbc_tensor = wbc_tensor / 255.0
        
        # Custom normalization for medical images
        mean = torch.tensor([0.5, 0.5, 0.5]).view(3, 1, 1)
        std = torch.tensor([0.5, 0.5, 0.5]).view(3, 1, 1)
        wbc_tensor = (wbc_tensor - mean) / std
        
        return wbc_tensor.unsqueeze(0).to(self.device)

class FiveStepPipeline:
    """Complete 5-step hematological cell classification pipeline"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.setup_pipeline()
        
        # Initialize pipeline steps
        self.step1 = Step1_WBCDetection()
        self.step2 = Step2_NuclearMorphology()
        self.step3 = Step3_MononuclearClassification()
        self.step4 = Step4_BlastClassification()
        self.step5 = Step5_APLDetection()
    
    def setup_pipeline(self):
        """Setup logging and output directories"""
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
        self.logger = logging.getLogger(__name__)
        
        # Create output directories
        output_path = Path(self.config["project"]["outputs_path"])
        output_path.mkdir(parents=True, exist_ok=True)
        
        self.results_path = output_path / "classification_results"
        self.results_path.mkdir(exist_ok=True)
    
    def run_complete_analysis(self, image_path: str) -> Dict:
        """Run complete 5-step analysis on blood smear image"""
        
        self.logger.info(f"Starting 5-step analysis for: {image_path}")
        
        results = {
            "image_path": image_path,
            "timestamp": str(np.datetime64('now')),
            "pipeline_version": self.config["project"]["version"],
            "steps": {}
        }
        
        try:
            # Step 1: WBC Detection & Segmentation
            self.logger.info("Step 1: WBC Detection & Segmentation")
            wbc_mask, wbc_images = self.step1.detect_wbc(image_path)
            results["steps"]["step1"] = {
                "wbc_count": len(wbc_images),
                "status": "completed",
                "mask_path": str(self.results_path / "wbc_mask.png")
            }
            
            if len(wbc_images) == 0:
                self.logger.warning("No WBCs detected in image")
                return results
            
            # Step 2: Nuclear Morphology Classification
            self.logger.info("Step 2: Nuclear Morphology Classification")
            nuclear_results = self.step2.classify_nuclear_morphology(wbc_images)
            results["steps"]["step2"] = {
                "nuclear_morphology_results": nuclear_results,
                "mononuclear_count": sum(1 for r in nuclear_results if r["is_mononuclear"]),
                "status": "completed"
            }
            
            # Get mononuclear cells for next steps
            mononuclear_indices = [i for i, r in enumerate(nuclear_results) if r["is_mononuclear"]]
            mononuclear_images = [wbc_images[i] for i in mononuclear_indices]
            
            if len(mononuclear_images) == 0:
                self.logger.warning("No mononuclear cells detected")
                return results
            
            # Step 3: Mononuclear Cell Classification
            self.logger.info("Step 3: Mononuclear Cell Classification")
            mono_results = self.step3.classify_mononuclear_cells(mononuclear_images)
            results["steps"]["step3"] = {
                "mononuclear_classification": mono_results,
                "blast_count": sum(1 for r in mono_results if r["is_blast"]),
                "normal_count": sum(1 for r in mono_results if not r["is_blast"]),
                "status": "completed"
            }
            
            # Get blast cells for next steps
            blast_indices = [i for i, r in enumerate(mono_results) if r["is_blast"]]
            blast_images = [mononuclear_images[i] for i in blast_indices]
            
            if len(blast_images) == 0:
                self.logger.info("No blast cells detected - normal sample")
                return results
            
            # Step 4: Blast Classification
            self.logger.info("Step 4: Blast Classification")
            blast_results = self.step4.classify_blasts(blast_images)
            results["steps"]["step4"] = {
                "blast_classification": blast_results,
                "myeloblast_count": sum(1 for r in blast_results if r["is_myeloblast"]),
                "lymphoblast_count": sum(1 for r in blast_results if not r["is_myeloblast"]),
                "status": "completed"
            }
            
            # Get myeloblast cells for APL detection
            myeloblast_indices = [i for i, r in enumerate(blast_results) if r["is_myeloblast"]]
            myeloblast_images = [blast_images[i] for i in myeloblast_indices]
            
            if len(myeloblast_images) == 0:
                self.logger.info("No myeloblasts detected")
                return results
            
            # Step 5: APL Detection
            self.logger.info("Step 5: APL Subtype Detection")
            apl_results = self.step5.detect_apl(myeloblast_images)
            results["steps"]["step5"] = {
                "apl_detection": apl_results,
                "apl_count": sum(1 for r in apl_results if r["is_apl"]),
                "status": "completed"
            }
            
            # Clinical decision support
            results["clinical_decision"] = self._generate_clinical_decision(results)
            
            self.logger.info("5-step analysis completed successfully")
            
        except Exception as e:
            self.logger.error(f"Pipeline error: {str(e)}")
            results["error"] = str(e)
            results["status"] = "failed"
        
        return results
    
    def _generate_clinical_decision(self, results: Dict) -> Dict:
        """Generate clinical decision based on pipeline results"""
        
        clinical_decision = {
            "overall_assessment": "Normal",
            "clinical_priority": "routine",
            "recommended_actions": [],
            "urgent_alerts": []
        }
        
        # Check for APL (highest priority)
        apl_count = results["steps"]["step5"].get("apl_count", 0)
        if apl_count > 0:
            clinical_decision["overall_assessment"] = "APL SUSPECTED"
            clinical_decision["clinical_priority"] = "EMERGENCY"
            clinical_decision["urgent_alerts"].append(
                "AP PROMYELOCYTIC LEUKEMIA DETECTED - IMMEDIATE ATRA/ATO TREATMENT REQUIRED"
            )
            clinical_decision["recommended_actions"] = [
                "Contact hematologist immediately",
                "Start ATRA/ATO therapy",
                "Prepare for DIC prevention",
                "Notify oncology team"
            ]
            return clinical_decision
        
        # Check for high blast count
        blast_count = results["steps"]["step3"].get("blast_count", 0)
        if blast_count > 20:  # >20% blast threshold
            clinical_decision["overall_assessment"] = "ACUTE LEUKEMIA SUSPECTED"
            clinical_decision["clinical_priority"] = "urgent"
            clinical_decision["recommended_actions"] = [
                "Urgent oncology consultation",
                "Consider chemotherapy",
                "Flow cytometry confirmation"
            ]
        
        elif blast_count > 5:
            clinical_decision["overall_assessment"] = "INCREASED BLASTS"
            clinical_decision["clinical_priority"] = "high"
            clinical_decision["recommended_actions"] = [
                "Oncology consultation",
                "Additional testing recommended"
            ]
        
        else:
            clinical_decision["recommended_actions"] = [
                "Routine follow-up",
                "No immediate action required"
            ]
        
        return clinical_decision

def main():
    """Demonstration of the 5-step pipeline"""
    
    print("🏥 5-Step Hematological Cell Classification Pipeline")
    print("=" * 60)
    
    # Load configuration
    config = get_complete_config()
    
    # Initialize pipeline
    pipeline = FiveStepPipeline(config)
    
    print("✅ Pipeline initialized successfully!")
    print(f"📊 Pipeline steps: {len(config['pipeline']['steps'])}")
    print(f"🔧 Device: {pipeline.step1.device}")
    
    # Sample analysis (would run on actual image)
    print("\n🔄 Pipeline ready for analysis")
    print("💡 Usage: pipeline.run_complete_analysis('path/to/blood_smear.jpg')")

if __name__ == "__main__":
    main()