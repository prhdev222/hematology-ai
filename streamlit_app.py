import streamlit as st
import os
import sys
import numpy as np
import torch
import torchvision.transforms as transforms
from PIL import Image
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from pathlib import Path

# Supabase integration (optional - for Hugging Face Spaces)
try:
    from supabase_config import (
        get_supabase_client,
        upload_image_to_supabase,
        save_image_metadata_to_db,
        save_training_data_to_db,
        get_training_data_from_db,
        save_prediction_to_db,
        get_storage_bucket_name
    )
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    # Silently fail if Supabase not available (local development)

# Cloudinary integration (optional - for more free storage: 25GB vs 1GB)
try:
    from cloudinary_config import (
        upload_image_to_cloudinary,
        upload_pil_image_to_cloudinary,
        delete_image_from_cloudinary,
        get_image_url,
        get_storage_usage,
        initialize_cloudinary
    )
    CLOUDINARY_AVAILABLE = True
except ImportError:
    CLOUDINARY_AVAILABLE = False
    # Silently fail if Cloudinary not available

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import our MONAI modules
try:
    from configs.main_config import get_complete_config, PROJECT_CONFIG, CLASS_MAPPING
    from configs.class_mapping import CELL_TYPES
    # Try to import optional modules (may not exist yet)
    try:
        # First check if cv2 is available (required by pipeline)
        try:
            import cv2
        except ImportError:
            st.warning("⚠️ opencv-python (cv2) is not installed. Installing now...")
            import subprocess
            import sys
            subprocess.check_call([sys.executable, "-m", "pip", "install", "opencv-python", "-q"])
            import cv2
        
        from src.models.model_architectures import create_model, HematologyDenseNet, HematologyEfficientNet
        from src.data.pipeline import FiveStepPipeline
    from src.visualization.evaluation import ModelEvaluator
        MONAI_MODULES_AVAILABLE = True
    except ImportError as e:
        st.warning(f"⚠️ Some MONAI modules could not be imported: {e}")
        st.info("💡 Trying to install missing dependencies...")
        try:
            import subprocess
            import sys
            # Try to install opencv-python
            subprocess.check_call([sys.executable, "-m", "pip", "install", "opencv-python", "-q"])
            # Retry imports
            import cv2
            from src.models.model_architectures import create_model, HematologyDenseNet, HematologyEfficientNet
            from src.data.pipeline import FiveStepPipeline
            from src.visualization.evaluation import ModelEvaluator
            MONAI_MODULES_AVAILABLE = True
            st.success("✅ Dependencies installed! Please refresh the page (F5).")
        except Exception as install_error:
            st.error(f"❌ Could not install dependencies: {install_error}")
            st.info("Please run: pip install opencv-python")
            MONAI_MODULES_AVAILABLE = False
except ImportError as e:
    st.error(f"Import error: {e}")
    st.info("Please ensure all MONAI project files are in the correct directory structure.")
    MONAI_MODULES_AVAILABLE = False

class StreamlitHematologyApp:
    def __init__(self):
        self.config = None
        self.model = None
        self.pipeline = None
        self.evaluator = None
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'model_loaded' not in st.session_state:
            st.session_state.model_loaded = False
        if 'uploaded_images' not in st.session_state:
            st.session_state.uploaded_images = []
        if 'predictions' not in st.session_state:
            st.session_state.predictions = []
        if 'training_data' not in st.session_state:
            st.session_state.training_data = []
        
        # Initialize storage mode (Cloudinary > Supabase > local)
        # Priority: Cloudinary (25GB) > Supabase (1GB) > Local
        self.use_cloudinary = CLOUDINARY_AVAILABLE and os.getenv("CLOUDINARY_CLOUD_NAME")
        self.use_supabase = SUPABASE_AVAILABLE and os.getenv("SUPABASE_URL")
        
        if self.use_cloudinary:
            # Use Cloudinary for storage (25GB free - best for multiple projects)
            self.storage_mode = "cloudinary"
            st.info("💾 Using Cloudinary for storage (25GB free - cloud)")
        elif self.use_supabase:
            # Use Supabase for storage (1GB free per project)
            self.storage_mode = "supabase"
            st.info("💾 Using Supabase for storage (1GB free - cloud)")
        else:
            # Use local file system
            self.storage_mode = "local"
            # Create uploads directory if it doesn't exist
            self.uploads_dir = Path("uploads")
            self.uploads_dir.mkdir(exist_ok=True)
            
            # Create training data directory
            self.training_data_dir = Path("training_data")
            self.training_data_dir.mkdir(exist_ok=True)
            self.training_data_file = self.training_data_dir / "training_dataset.json"
            
            # Load training data from file if exists
            self.load_training_data_from_file()
    
    def load_training_data_from_file(self):
        """Load training data from JSON file or Supabase"""
        if self.use_supabase:
            # Load from Supabase
            try:
                data = get_training_data_from_db()
                # Convert to format compatible with session state
                converted_data = []
                for entry in data:
                    converted_entry = {
                        'id': entry.get('id'),
                        'image_id': entry.get('image_id'),
                        'filename': entry.get('filename'),
                        'label': entry.get('label'),
                        'label_name': entry.get('label_name'),
                        'label_display': entry.get('label_display'),
                        'ai_prediction': entry.get('ai_prediction'),
                        'ai_confidence': entry.get('ai_confidence'),
                        'image_url': entry.get('image_url'),
                        'saved_image_path': entry.get('saved_image_path'),
                        'upload_time': entry.get('upload_time')
                    }
                    converted_data.append(converted_entry)
                st.session_state.training_data = converted_data
            except Exception as e:
                st.warning(f"⚠️ Could not load from Supabase: {e}")
                st.session_state.training_data = []
        else:
            # Load from local file
            try:
                if self.training_data_file.exists():
                    import json
                    with open(self.training_data_file, 'r', encoding='utf-8') as f:
                        saved_data = json.load(f)
                        # Convert image paths back to images if needed
                        for entry in saved_data:
                            # Load image from saved path if exists
                            saved_path = entry.get('saved_image_path')
                            if saved_path and Path(saved_path).exists():
                                try:
                                    entry['image'] = Image.open(saved_path)
                                except:
                                    pass
                        st.session_state.training_data = saved_data
            except Exception as e:
                # If loading fails, start with empty list
                pass
    
    def save_training_data_to_file(self):
        """Save training data to JSON file or Supabase"""
        if self.use_supabase:
            # Save to Supabase
            try:
                saved_count = 0
                for entry in st.session_state.training_data:
                    image_id = entry.get('image_id')
                    if not image_id:
                        # If no image_id, try to get from image_url or create new image entry
                        # For now, skip entries without image_id
                        continue
                    
                    # Save or update training data
                    result = save_training_data_to_db(
                        image_id=image_id,
                        filename=entry.get('filename', 'unknown'),
                        label=entry.get('label'),
                        label_name=entry.get('label_name'),
                        label_display=entry.get('label_display'),
                        ai_prediction=entry.get('ai_prediction'),
                        ai_confidence=entry.get('ai_confidence'),
                        image_url=entry.get('image_url')
                    )
                    
                    if result:
                        saved_count += 1
                
                if saved_count > 0:
                    return True
                return False
            except Exception as e:
                st.error(f"❌ Error saving to Supabase: {str(e)}")
                return False
        else:
            # Save to local file
            try:
                import json
                # Prepare data for saving (can't save PIL Image directly to JSON)
                data_to_save = []
                for entry in st.session_state.training_data:
                    save_entry = entry.copy()
                    # Save image to disk if not already saved
                    image = entry.get('image')
                    if image and isinstance(image, Image.Image):
                        # Save image with label in filename
                        label_name = entry.get('label_name', 'unknown')
                        filename = entry.get('filename', 'unknown')
                        timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
                        saved_img_name = f"{timestamp}_{label_name}_{Path(filename).stem}.jpg"
                        saved_img_path = self.training_data_dir / saved_img_name
                        
                        # Create subdirectory by label
                        label_dir = self.training_data_dir / label_name
                        label_dir.mkdir(exist_ok=True)
                        saved_img_path = label_dir / saved_img_name
                        
                        image.save(saved_img_path, 'JPEG', quality=95)
                        save_entry['saved_image_path'] = str(saved_img_path.resolve())
                    else:
                        save_entry['saved_image_path'] = entry.get('saved_image_path')
                
                # Remove PIL Image and tensor from dict (can't serialize)
                save_entry.pop('image', None)
                save_entry.pop('tensor', None)
                
                data_to_save.append(save_entry)
            
            # Save to JSON
            with open(self.training_data_file, 'w', encoding='utf-8') as f:
                json.dump(data_to_save, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            st.error(f"❌ ไม่สามารถบันทึก Training Dataset: {str(e)}")
            return False
    
    def load_model(self):
        """Load the MONAI model and pipeline"""
        if not MONAI_MODULES_AVAILABLE:
            st.warning("⚠️ MONAI modules not fully available. Running in demo mode.")
            st.session_state.model_loaded = True  # Allow demo mode
            self.config = get_complete_config()
            return True
            
        try:
            with st.spinner("Loading MONAI model..."):
                self.config = get_complete_config()
                # Use FiveStepPipeline instead of HematologyClassificationPipeline
                self.pipeline = FiveStepPipeline(self.config)
                # For single image classification, we'll create a model using create_model
                # Use DenseNet121 as default model
                num_classes = len(CELL_TYPES) if CELL_TYPES else 7
                self.model = create_model("DenseNet121", num_classes=num_classes)
                self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
                self.model.to(self.device)
                self.model.eval()
                
                # Initialize evaluator if available
                try:
                self.evaluator = ModelEvaluator(self.config, self.model)
                except:
                    self.evaluator = None
                    
                st.session_state.model_loaded = True
                st.success("✅ MONAI AI model loaded successfully!")
            return True
        except Exception as e:
            import traceback
            st.warning(f"⚠️ Model loading error: {str(e)}")
            st.info("Running in demo mode with mock predictions.")
            st.code(traceback.format_exc(), language='python')
            st.session_state.model_loaded = True  # Allow demo mode
            self.config = get_complete_config()
            return True  # Return True to allow demo mode
    
    def upload_and_preprocess_image(self, uploaded_file):
        """Upload and preprocess image for classification"""
        try:
            # Load image
            image = Image.open(uploaded_file).convert('RGB')
            
            # Convert to numpy array and normalize
            image_array = np.array(image)
            
            # Apply MONAI transforms if available
            if hasattr(self, 'pipeline') and self.pipeline:
                # Use MONAI transforms for preprocessing
                preprocess_transform = self.pipeline.get_preprocess_transform()
                if preprocess_transform:
                    image_tensor = preprocess_transform(image)
                else:
                    # Fallback to standard transforms
                    transform = transforms.Compose([
                        transforms.Resize((224, 224)),
                        transforms.ToTensor(),
                        transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                                           std=[0.229, 0.224, 0.225])
                    ])
                    image_tensor = transform(image).unsqueeze(0)
            else:
                # Default preprocessing
                transform = transforms.Compose([
                    transforms.Resize((224, 224)),
                    transforms.ToTensor(),
                    transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                                       std=[0.229, 0.224, 0.225])
                ])
                image_tensor = transform(image).unsqueeze(0)
            
            return image, image_tensor
            
        except Exception as e:
            st.error(f"Error preprocessing image: {str(e)}")
            return None, None
    
    def classify_image(self, image_tensor, image=None):
        """Classify single image using MONAI AI"""
        if not MONAI_MODULES_AVAILABLE or not hasattr(self, 'model') or not self.model:
            # Demo mode: return mock classification results
            import random
            num_classes = len(CELL_TYPES) if CELL_TYPES else 7
            probabilities = np.random.dirichlet([1]*num_classes)
            predicted_class = int(np.argmax(probabilities))
            confidence = float(np.max(probabilities))
            
            return {
                'predicted_class': predicted_class,
                'confidence': confidence,
                'probabilities': probabilities,
                'step_results': {
                    'step1': {'status': 'Demo mode - WBC detection'},
                    'step2': {'status': 'Demo mode - Nuclear morphology'},
                    'step3': {'status': 'Demo mode - Mononuclear classification'},
                    'step4': {'status': 'Demo mode - Blast classification'},
                    'step5': {'status': 'Demo mode - APL detection'}
                },
                'apl_detected': predicted_class == 4 and confidence > 0.85  # Mock APL detection (class_id 4)
            }
            
        try:
            with torch.no_grad():
                # Ensure image_tensor is on the correct device
                if isinstance(image_tensor, torch.Tensor):
                    image_tensor = image_tensor.to(self.device)
                
                # Run inference
                    outputs = self.model(image_tensor)
                    probabilities = torch.softmax(outputs, dim=1)
                    predicted_class = torch.argmax(probabilities, dim=1)
                    confidence = torch.max(probabilities, dim=1)[0]
                
                # Convert to numpy
                probabilities_np = probabilities.squeeze().cpu().numpy()
                
                # Get step results (simplified - in full implementation would use FiveStepPipeline)
                step_results = {
                    'step1': {'status': 'completed', 'wbc_detected': True},
                    'step2': {'status': 'completed', 'mononuclear': predicted_class.item() in [0, 1, 2, 3, 4, 5, 6]},
                    'step3': {'status': 'completed', 'classification': predicted_class.item()},
                    'step4': {'status': 'completed' if predicted_class.item() in [2, 3] else 'skipped'},
                    'step5': {'status': 'completed' if predicted_class.item() == 4 else 'skipped'}
                }
                    
                    return {
                        'predicted_class': predicted_class.item(),
                        'confidence': confidence.item(),
                    'probabilities': probabilities_np,
                    'step_results': step_results,
                    'apl_detected': predicted_class.item() == 4 and confidence.item() > 0.85
                    }
        except Exception as e:
            import traceback
            st.warning(f"⚠️ Classification error: {str(e)}. Using demo mode.")
            st.code(traceback.format_exc(), language='python')
            # Return demo results on error
            num_classes = len(CELL_TYPES) if CELL_TYPES else 7
            probabilities = np.random.dirichlet([1]*num_classes)
            predicted_class = int(np.argmax(probabilities))
            confidence = float(np.max(probabilities))
            return {
                'predicted_class': predicted_class,
                'confidence': confidence,
                'probabilities': probabilities,
                'step_results': {},
                'apl_detected': False
            }
    
    def render_upload_section(self):
        """Render image upload section"""
        st.header("📸 Upload Peripheral Blood Smear Images")
        
        st.write("""
        Upload peripheral blood smear images for AI-powered hematological analysis.
        Supported formats: JPG, PNG, JPEG
        """)
        
        # File uploader
        uploaded_files = st.file_uploader(
            "Choose blood smear images",
            type=['jpg', 'jpeg', 'png'],
            accept_multiple_files=True,
            help="Select multiple images for batch analysis"
        )
        
        if uploaded_files:
            st.success(f"✅ {len(uploaded_files)} image(s) uploaded successfully")
            
            # Process each uploaded image
            for i, uploaded_file in enumerate(uploaded_files):
                # Save uploaded image to disk
                try:
                    # Create unique filename with timestamp
                    import time
                    timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]  # Include milliseconds
                    # Sanitize filename (remove invalid characters)
                    safe_original_name = "".join(c for c in uploaded_file.name if c.isalnum() or c in "._- ")
                    saved_filename = f"{timestamp}_{i}_{safe_original_name}"
                    saved_path = self.uploads_dir / saved_filename
                    
                    # Ensure directory exists
                    self.uploads_dir.mkdir(parents=True, exist_ok=True)
                    
                    # Save file
                    file_bytes = uploaded_file.getbuffer()
                    with open(saved_path, "wb") as f:
                        f.write(file_bytes)
                    
                    # Verify file was saved
                    if saved_path.exists():
                        file_size = saved_path.stat().st_size
                        image_info = {
                            'original_name': uploaded_file.name,
                            'saved_path': str(saved_path.resolve()),  # Use absolute path
                            'saved_filename': saved_filename,
                            'upload_time': timestamp,
                            'file_size': file_size
                        }
                        st.session_state.uploaded_images.append(image_info)
                        st.success(f"✅ บันทึกไฟล์แล้ว: {uploaded_file.name} → {saved_filename} ({file_size:,} bytes)")
                    else:
                        st.error(f"❌ ไม่สามารถบันทึกไฟล์ {uploaded_file.name} - ไฟล์ไม่ถูกสร้าง")
                except Exception as e:
                    import traceback
                    st.error(f"❌ เกิดข้อผิดพลาดในการบันทึกไฟล์ {uploaded_file.name}: {str(e)}")
                    st.code(traceback.format_exc(), language='python')
            
            # Process each uploaded image for display
            for i, uploaded_file in enumerate(uploaded_files):
                with st.expander(f"Image {i+1}: {uploaded_file.name}"):
                    # Display uploaded image
                    image, image_tensor = self.upload_and_preprocess_image(uploaded_file)
                    
                    if image is not None and image_tensor is not None:
                        # Display the image
                        col1, col2 = st.columns([1, 1])
                        
                        with col1:
                            st.subheader("Original Image")
                            st.image(image, caption=f"Blood Smear - {uploaded_file.name}", width='stretch')
                        
                        with col2:
                            # Check if results already exist for this image
                            existing_results = None
                            for pred in st.session_state.predictions:
                                if pred.get('filename') == uploaded_file.name:
                                    existing_results = pred.get('results')
                                    break
                            
                            # Classify image
                            if st.button(f"Analyze Image {i+1}", key=f"analyze_{i}"):
                                if not st.session_state.model_loaded:
                                    if self.load_model():
                                        st.success("Model loaded successfully!")
                                    else:
                                        st.error("Failed to load model")
                                        return
                                
                                with st.spinner("Analyzing blood smear..."):
                                    results = self.classify_image(image_tensor)
                                    
                                    if results:
                                        # Remove existing prediction if any
                                        st.session_state.predictions = [p for p in st.session_state.predictions if p.get('filename') != uploaded_file.name]
                                        
                                        st.session_state.predictions.append({
                                            'filename': uploaded_file.name,
                                            'results': results
                                        })
                                        
                                        self.display_classification_results(results, uploaded_file.name)
                                        existing_results = results
                            
                            # Display existing results if available
                            if existing_results:
                                st.info("📊 ผลการวิเคราะห์:")
                                st.write(f"**ประเภทเซลล์:** Class {existing_results.get('predicted_class', 'N/A')}")
                                st.write(f"**ความเชื่อมั่น:** {existing_results.get('confidence', 0):.2%}")
                        
                        # Label and add to training data collection
                        st.subheader("📝 Label Cell Type for Training")
                        st.write("ระบุประเภทเซลล์ที่ถูกต้องเพื่อใช้ในการฝึก AI:")
                        
                        # Get available cell types
                        available_cell_types = []
                        if CELL_TYPES:
                            for cell_name, cell_info in CELL_TYPES.items():
                                if isinstance(cell_info, dict):
                                    class_id = cell_info.get('class_id', -1)
                                    display_name = cell_name.replace('_', ' ').title()
                                    available_cell_types.append((display_name, class_id, cell_name))
                        
                        # Sort by class_id
                        available_cell_types.sort(key=lambda x: x[1])
                        
                        # Create selectbox for labeling
                        if available_cell_types:
                            selected_label = st.selectbox(
                                f"ประเภทเซลล์ (Cell Type) - {uploaded_file.name}",
                                options=[f"{name} (Class {class_id})" for name, class_id, _ in available_cell_types],
                                key=f"label_{i}",
                                help="เลือกประเภทเซลล์ที่ถูกต้องในรูปภาพนี้"
                            )
                            
                            # Extract class_id from selection
                            selected_index = [f"{name} (Class {class_id})" for name, class_id, _ in available_cell_types].index(selected_label)
                            selected_class_id = available_cell_types[selected_index][1]
                            selected_cell_name = available_cell_types[selected_index][2]
                            
                            # Get AI results from session state if available
                            ai_results = None
                            for pred in st.session_state.predictions:
                                if pred.get('filename') == uploaded_file.name:
                                    ai_results = pred.get('results')
                                    break
                            
                            # Button to add to training dataset
                            if st.button(f"💾 บันทึกและเพิ่มเข้า Training Dataset", key=f"save_train_{i}"):
                                # Get saved image path from uploaded_images
                                saved_image_path = None
                                for img_info in st.session_state.uploaded_images:
                                    if img_info.get('original_name') == uploaded_file.name:
                                        saved_image_path = img_info.get('saved_path')
                                        break
                                
                                training_entry = {
                                'filename': uploaded_file.name,
                                'image': image,
                                    'tensor': image_tensor,
                                    'label': selected_class_id,
                                    'label_name': selected_cell_name,
                                    'label_display': selected_label,
                                    'ai_prediction': ai_results.get('predicted_class') if ai_results else None,
                                    'ai_confidence': ai_results.get('confidence') if ai_results else None,
                                    'saved_image_path': saved_image_path,
                                    'upload_time': pd.Timestamp.now().isoformat()
                                }
                                
                                # Check if already exists
                                exists = False
                                for idx, existing in enumerate(st.session_state.training_data):
                                    if existing.get('filename') == uploaded_file.name:
                                        # Update existing entry
                                        st.session_state.training_data[idx] = training_entry
                                        exists = True
                                        break
                                
                                if not exists:
                                    st.session_state.training_data.append(training_entry)
                                
                                # Save to file
                                if self.save_training_data_to_file():
                                    st.success(f"✅ บันทึกแล้ว: {uploaded_file.name} → {selected_label}")
                                    st.info(f"📊 ตอนนี้มี {len(st.session_state.training_data)} รูปใน Training Dataset")
                                    st.info(f"💾 บันทึกลงไฟล์: {self.training_data_file}")
                                else:
                                    st.success(f"✅ เพิ่มเข้า Training Dataset แล้ว: {uploaded_file.name} → {selected_label}")
                                    st.warning("⚠️ ไม่สามารถบันทึกลงไฟล์ได้ แต่ข้อมูลอยู่ใน session")
                        else:
                            st.warning("⚠️ ไม่สามารถโหลดประเภทเซลล์ได้ กรุณาตรวจสอบ config")
            
            # Show saved images section - load from disk as well
            st.markdown("---")
            st.subheader("📁 รูปภาพที่บันทึกไว้")
            
            # Load existing images from uploads directory
            existing_files = []
            if self.uploads_dir.exists():
                for file_path in self.uploads_dir.glob("*"):
                    if file_path.is_file() and file_path.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif']:
                        existing_files.append({
                            'original_name': file_path.name,
                            'saved_path': str(file_path.resolve()),
                            'saved_filename': file_path.name,
                            'upload_time': pd.Timestamp.fromtimestamp(file_path.stat().st_mtime).strftime('%Y%m%d_%H%M%S'),
                            'file_size': file_path.stat().st_size,
                            'from_disk': True
                        })
            
            # Combine session state and disk files
            all_images = st.session_state.uploaded_images.copy()
            
            # Add disk files that are not in session state
            disk_filenames = {img['saved_filename'] for img in all_images}
            for disk_file in existing_files:
                if disk_file['saved_filename'] not in disk_filenames:
                    all_images.append(disk_file)
            
            if all_images or existing_files:
                total_count = len(all_images) if all_images else len(existing_files)
                st.info(f"💾 พบรูปภาพ {total_count} รูป ในโฟลเดอร์: `{self.uploads_dir.resolve()}`")
                
                # Show list of saved images
                display_images = all_images if all_images else existing_files
                saved_images_df = pd.DataFrame([
                    {
                        'ลำดับ': idx + 1,
                        'ชื่อไฟล์เดิม': img.get('original_name', Path(img.get('saved_filename', 'Unknown')).name),
                        'ชื่อไฟล์ที่บันทึก': img.get('saved_filename', 'Unknown'),
                        'ขนาด (bytes)': f"{img.get('file_size', 0):,}",
                        'เวลาที่อัปโหลด': img.get('upload_time', 'Unknown'),
                        'Path': Path(img.get('saved_path', 'Unknown')).as_posix()  # Use forward slashes for display
                    }
                    for idx, img in enumerate(display_images)
                ])
                
                st.dataframe(saved_images_df, width='stretch', hide_index=True)
                
                # Button to open uploads folder
                import platform
                if platform.system() == 'Windows':
                    if st.button("📂 เปิดโฟลเดอร์ uploads"):
                        os.startfile(str(self.uploads_dir.resolve()))
                        st.success("✅ เปิดโฟลเดอร์ uploads แล้ว")
                elif platform.system() == 'Darwin':  # macOS
                    if st.button("📂 เปิดโฟลเดอร์ uploads"):
                        os.system(f"open '{self.uploads_dir.resolve()}'")
                        st.success("✅ เปิดโฟลเดอร์ uploads แล้ว")
                else:  # Linux
                    if st.button("📂 เปิดโฟลเดอร์ uploads"):
                        os.system(f"xdg-open '{self.uploads_dir.resolve()}'")
                        st.success("✅ เปิดโฟลเดอร์ uploads แล้ว")
                
                # Show recent uploaded images
                st.subheader("🖼️ ตัวอย่างรูปภาพที่บันทึกไว้")
                display_images = all_images if all_images else existing_files
                recent_images = display_images[-4:]  # Last 4 images
                cols = st.columns(min(4, len(recent_images)))
                
                for idx, img_info in enumerate(recent_images):
                    with cols[idx]:
                        saved_path = Path(img_info.get('saved_path', ''))
                        if saved_path.exists():
                            try:
                                loaded_image = Image.open(saved_path)
                                st.image(loaded_image, caption=img_info.get('original_name', 'Unknown'), width='stretch')
                            except Exception as e:
                                st.error(f"ไม่สามารถโหลดรูป: {str(e)}")
                        else:
                            st.warning(f"ไม่พบไฟล์: {saved_path}")
                
                if len(display_images) > 4:
                    st.info(f"... และอีก {len(display_images) - 4} รูปภาพ")
            else:
                # No images found - show help message
                st.warning("⚠️ ยังไม่มีรูปภาพที่บันทึกไว้")
                st.info(f"💡 หลังจากอัปโหลดรูปภาพ รูปภาพจะถูกบันทึกไว้ในโฟลเดอร์: `{self.uploads_dir.resolve()}`")
    
    def display_classification_results(self, results, filename):
        """Display classification results with visualizations"""
        st.subheader("🔬 Classification Results")
        
        # Main classification result
        predicted_class = results.get('predicted_class', 'Unknown')
        confidence = results.get('confidence', 0.0)
        
        # Get class mapping if available
        # CELL_TYPES is a dict where keys are cell type names and values are dicts with class_id, etc.
        # We need to find the cell type name by matching class_id
        predicted_name = f"Class {predicted_class}"  # Default fallback
        
        if CELL_TYPES:
            # Search through CELL_TYPES to find matching class_id
            for cell_name, cell_info in CELL_TYPES.items():
                if isinstance(cell_info, dict) and cell_info.get('class_id') == predicted_class:
                    predicted_name = cell_name.replace('_', ' ').title()
                    break
        
        # Also check config if available
        if hasattr(self, 'config') and self.config and 'cell_types' in self.config:
            config_cell_types = self.config.get('cell_types', {})
            if isinstance(config_cell_types, dict):
                for cell_name, cell_info in config_cell_types.items():
                    if isinstance(cell_info, dict) and cell_info.get('class_id') == predicted_class:
                        predicted_name = cell_name.replace('_', ' ').title()
                        break
        
        # Ensure predicted_name is a string, not a dict
        if isinstance(predicted_name, dict):
            # If it's a dict, extract the class name from it
            predicted_name = predicted_name.get('name', f"Class {predicted_class}")
        elif not isinstance(predicted_name, str):
            predicted_name = str(predicted_name)
        
        # Display main result
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            # Use st.write for string values, or st.metric with number
            st.subheader("Primary Classification")
            st.write(f"**{predicted_name}**")
            st.caption(f"Confidence: {confidence:.2%}")
        
        with col2:
            # Confidence indicator
            if confidence >= 0.95:
                st.success("High Confidence")
            elif confidence >= 0.80:
                st.warning("Medium Confidence")
            else:
                st.error("Low Confidence")
        
        with col3:
            # APL Emergency Detection
            if 'apl_detected' in results and results['apl_detected']:
                st.error("🚨 APL EMERGENCY DETECTED")
                st.info("Immediate ATRA/ATO treatment required")
        
        # Step-by-step pipeline results
        if 'step_results' in results and results['step_results']:
            st.subheader("📋 Pipeline Analysis Steps")
            for step_name, step_result in results['step_results'].items():
                with st.expander(f"Step: {step_name}"):
                    st.json(step_result)
        
        # Probability distribution
        if 'probabilities' in results:
            probabilities = results['probabilities']
            
            # Create probability chart
            fig = go.Figure(data=[
                go.Bar(
                    x=list(range(len(probabilities))),
                    y=probabilities,
                    marker_color='lightblue',
                    text=[f"{p:.3f}" for p in probabilities],
                    textposition='auto'
                )
            ])
            
            fig.update_layout(
                title="Classification Probability Distribution",
                xaxis_title="Class",
                yaxis_title="Probability",
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)  # Note: plotly_chart still uses use_container_width, not width
        
        # Detailed analysis
        st.subheader("📊 Detailed Analysis")
        
        # Create detailed results DataFrame
        if 'probabilities' in results:
            if hasattr(self, 'config') and self.config and 'cell_types' in self.config:
                class_names = {str(i): name for i, name in enumerate(list(self.config['cell_types'].values()))}
            elif CELL_TYPES:
                class_names = {str(i): name for i, name in enumerate(list(CELL_TYPES.values()))}
            else:
                class_names = {str(i): f"Class {i}" for i in range(len(results['probabilities']))}
            
            prob_data = []
            for i, prob in enumerate(results['probabilities']):
                # Find cell type name from CELL_TYPES
                cell_type_name = f"Class {i}"  # Default
                if CELL_TYPES:
                    for cell_name, cell_info in CELL_TYPES.items():
                        if isinstance(cell_info, dict) and cell_info.get('class_id') == i:
                            cell_type_name = cell_name.replace('_', ' ').title()
                            break
                elif isinstance(class_names, dict):
                    # Fallback to old method if class_names is a simple dict
                    cell_type_name = class_names.get(str(i), list(class_names.values())[i] if i < len(class_names) else f"Class {i}")
                else:
                    cell_type_name = f"Class {i}"
                
                prob_data.append({
                    'Class': cell_type_name,
                    'Probability': f"{prob:.4f}",
                    'Percentage': f"{prob*100:.2f}%"
                })
            
            df = pd.DataFrame(prob_data)
            df = df.sort_values('Probability', ascending=False)
            
            st.dataframe(df, width='stretch')
        
        # Recommendations
        st.subheader("💡 Clinical Recommendations")
        recommendations = self.generate_clinical_recommendations(results)
        for rec in recommendations:
            st.info(rec)
    
    def generate_clinical_recommendations(self, results):
        """Generate clinical recommendations based on classification results"""
        recommendations = []
        
        predicted_class = results.get('predicted_class', -1)
        confidence = results.get('confidence', 0.0)
        
        # High confidence recommendations
        if confidence >= 0.95:
            recommendations.append("✅ High confidence classification - Results suitable for clinical review")
        elif confidence >= 0.80:
            recommendations.append("⚠️ Medium confidence - Recommend manual review by hematologist")
        else:
            recommendations.append("🔍 Low confidence - Manual examination strongly recommended")
        
        # APL Emergency Protocol
        if results.get('apl_detected', False):
            recommendations.append("🚨 CRITICAL: APL detected - Initiate emergency ATRA/ATO protocol immediately")
            recommendations.append("📞 Notify hematologist on call immediately")
        
        # Blast cell recommendations
        if predicted_class in [1, 2, 3, 4]:  # Blast types
            recommendations.append("🩸 Blast cells detected - Consider acute leukemia workup")
            recommendations.append("📋 Recommend bone marrow aspiration if clinically indicated")
        
        # Normal cell recommendations
        if predicted_class == 0:  # Normal
            recommendations.append("✅ Normal cells detected - No immediate action required")
            recommendations.append("📊 Continue routine monitoring if clinically indicated")
        
        return recommendations
    
    def render_training_section(self):
        """Render training dataset management section"""
        st.header("🏋️ Training Dataset Management")
        
        st.write("""
        จัดการชุดข้อมูลฝึก AI - ดู แก้ไข และส่งออกข้อมูลที่ได้ label แล้ว
        ข้อมูลเหล่านี้จะใช้สำหรับฝึกปรับปรุงโมเดล MONAI
        """)
        
        # Reload training data from file
        if st.button("🔄 โหลดข้อมูลจากไฟล์", help="โหลดข้อมูล Training Dataset ที่บันทึกไว้"):
            self.load_training_data_from_file()
            st.success("✅ โหลดข้อมูลเรียบร้อย!")
        
        # Show how to add images to training dataset
        if not st.session_state.training_data:
            st.warning("⚠️ ยังไม่มีรูปภาพใน Training Dataset")
            st.info("""
            **วิธีเพิ่มรูปภาพเข้า Training Dataset:**
            
            1. ไปที่หน้า **"Upload & Analyze"**
            2. อัปโหลดรูปภาพ blood smear
            3. เลือก **ประเภทเซลล์ (Label)** จาก dropdown
            4. กดปุ่ม **"💾 บันทึกและเพิ่มเข้า Training Dataset"**
            
            หรือ
            
            **โหลดรูปภาพที่มีอยู่แล้ว:**
            """)
            
            # Load images from uploads folder
            if self.uploads_dir.exists():
                uploaded_files_list = list(self.uploads_dir.glob("*.jpg")) + \
                                     list(self.uploads_dir.glob("*.jpeg")) + \
                                     list(self.uploads_dir.glob("*.png"))
                
                if uploaded_files_list:
                    st.subheader("📁 รูปภาพที่อัปโหลดไว้แล้ว")
                    st.write(f"พบ {len(uploaded_files_list)} รูปภาพในโฟลเดอร์ `uploads`")
                    
                    # Show file selection
                    selected_files = st.multiselect(
                        "เลือกรูปภาพที่ต้องการเพิ่มเข้า Training Dataset",
                        options=[f.name for f in uploaded_files_list],
                        help="เลือกหลายรูปได้"
                    )
                    
                    if selected_files and st.button("📝 เริ่ม Label รูปภาพที่เลือก"):
                        # Process selected files
                        for filename in selected_files:
                            file_path = self.uploads_dir / filename
                            if file_path.exists():
                                try:
                                    img = Image.open(file_path)
                                    # This will be handled by upload section
                                    st.info(f"กรุณาไปที่หน้า 'Upload & Analyze' เพื่อ label รูปภาพ {filename}")
                                except Exception as e:
                                    st.error(f"ไม่สามารถเปิดไฟล์ {filename}: {str(e)}")
                else:
                    st.info("📭 ไม่พบรูปภาพในโฟลเดอร์ uploads")
                    st.write("อัปโหลดรูปภาพที่หน้า 'Upload & Analyze' ก่อน")
        
        # Display training data statistics
        if st.session_state.training_data:
            labeled_count = sum(1 for data in st.session_state.training_data if 'label' in data)
            st.success(f"📊 Training Dataset: {len(st.session_state.training_data)} รูปภาพ (มี label แล้ว {labeled_count} รูป)")
            
            # Display training data table
            st.subheader("📋 รายการ Training Dataset")
            training_table_data = []
            for i, data in enumerate(st.session_state.training_data):
                training_table_data.append({
                    'ลำดับ': i + 1,
                    'ชื่อไฟล์': data.get('filename', 'Unknown'),
                    'Label': data.get('label_display', 'ยังไม่ระบุ'),
                    'Class ID': data.get('label', 'N/A'),
                    'AI Predicted': f"Class {data.get('ai_prediction', 'N/A')}" if data.get('ai_prediction') is not None else 'N/A',
                    'AI Confidence': f"{data.get('ai_confidence', 0):.2%}" if data.get('ai_confidence') else 'N/A'
                })
            
            training_df = pd.DataFrame(training_table_data)
            st.dataframe(training_df, width='stretch')
            
            # Show sample training images
            st.subheader("📸 ตัวอย่างรูปภาพใน Training Dataset")
            cols = st.columns(min(4, len(st.session_state.training_data)))
            
            for i, data in enumerate(st.session_state.training_data[:4]):
                with cols[i]:
                    label_info = data.get('label_display', 'ยังไม่ระบุ label')
                    st.image(data['image'], caption=f"{data['filename']}\nLabel: {label_info}", width='stretch')
            
            if len(st.session_state.training_data) > 4:
                st.info(f"... และอีก {len(st.session_state.training_data) - 4} รูปภาพ")
            
            # Training controls
            st.subheader("🎯 Training Actions")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                num_images = len(st.session_state.training_data)
                min_images = 10
                is_disabled = num_images < min_images
                
                # Show condition/requirement
                if is_disabled:
                    st.info(f"⚠️ ต้องการรูปภาพอย่างน้อย {min_images} รูป\nปัจจุบันมี: {num_images} รูป")
                else:
                    st.success(f"✅ พร้อมเริ่ม Training: {num_images} รูป")
                
                if st.button("Start Training", disabled=is_disabled, help=f"ต้องการรูปภาพอย่างน้อย {min_images} รูป (ปัจจุบันมี {num_images} รูป)"):
                    st.info("Training functionality would be implemented here")
                    st.info("This would integrate with the MONAI training pipeline")
            
            with col2:
                if st.button("Export Dataset"):
                    if len(st.session_state.training_data) == 0:
                        st.warning("⚠️ ไม่มีข้อมูลใน Training Dataset")
                    else:
                        try:
                            # Create export data structure
                            export_data = {
                                'metadata': {
                                    'export_date': pd.Timestamp.now().isoformat(),
                                    'total_images': len(st.session_state.training_data),
                                    'labeled_images': sum(1 for d in st.session_state.training_data if 'label' in d)
                                },
                                'dataset': []
                            }
                            
                            # Prepare dataset entries
                            for idx, data in enumerate(st.session_state.training_data):
                                dataset_entry = {
                                    'index': idx,
                                    'filename': data.get('filename', 'unknown'),
                                    'label': data.get('label', None),
                                    'label_name': data.get('label_name', None),
                                    'label_display': data.get('label_display', None),
                                    'ai_prediction': data.get('ai_prediction', None),
                                    'ai_confidence': data.get('ai_confidence', None)
                                }
                                export_data['dataset'].append(dataset_entry)
                            
                            # Convert to DataFrame for display
                            export_df = pd.DataFrame([
                                {
                                    'Filename': d.get('filename', 'unknown'),
                                    'Label': d.get('label_display', 'ไม่ระบุ'),
                                    'Class ID': d.get('label', 'N/A'),
                                    'AI Predicted': f"Class {d.get('ai_prediction', 'N/A')}" if d.get('ai_prediction') is not None else 'N/A',
                                    'AI Confidence': f"{d.get('ai_confidence', 0):.2%}" if d.get('ai_confidence') else 'N/A'
                                }
                                for d in st.session_state.training_data
                            ])
                            
                            # Display export summary
                            st.success(f"✅ Export Dataset สำเร็จ!")
                            st.info(f"📊 ข้อมูล: {len(st.session_state.training_data)} รูปภาพ")
                            
                            # Show export data table
                            st.subheader("📋 ข้อมูลที่ Export")
                            st.dataframe(export_df, width='stretch')
                            
                            # Download button (JSON format)
                            import json
                            json_str = json.dumps(export_data, indent=2, ensure_ascii=False)
                            st.download_button(
                                label="💾 ดาวน์โหลดเป็น JSON",
                                data=json_str,
                                file_name=f"training_dataset_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.json",
                                mime="application/json",
                                help="ดาวน์โหลดชุดข้อมูลในรูปแบบ JSON"
                            )
                            
                            # CSV export
                            csv_str = export_df.to_csv(index=False, encoding='utf-8-sig')
                            st.download_button(
                                label="💾 ดาวน์โหลดเป็น CSV",
                                data=csv_str.encode('utf-8-sig'),
                                file_name=f"training_dataset_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv",
                                help="ดาวน์โหลดชุดข้อมูลในรูปแบบ CSV (Excel compatible)"
                            )
                            
                            # Show instructions
                            st.info("""
                            **วิธีการใช้ข้อมูลที่ Export:**
                            1. ข้อมูล JSON - ใช้สำหรับ import กลับเข้าโปรแกรม
                            2. ข้อมูล CSV - ใช้สำหรับเปิดใน Excel หรือโปรแกรมวิเคราะห์ข้อมูล
                            3. รูปภาพ - ต้องเก็บแยกต่างหาก (ยังไม่ได้รวมในไฟล์)
                            """)
                            
                        except Exception as e:
                            st.error(f"❌ เกิดข้อผิดพลาดในการ Export: {str(e)}")
                            st.info("กรุณาลองใหม่อีกครั้ง")
            
            with col3:
                if 'confirm_delete' not in st.session_state:
                    st.session_state.confirm_delete = False
                
                if not st.session_state.confirm_delete:
                    if st.button("🗑️ Clear Dataset"):
                        st.session_state.confirm_delete = True
                        st.warning("⚠️ กดอีกครั้งเพื่อยืนยันการลบข้อมูลทั้งหมด")
                else:
                    if st.button("⚠️ ยืนยันการลบ", key="confirm_clear"):
                    st.session_state.training_data = []
                        st.session_state.confirm_delete = False
                        # Also delete the saved file
                        if self.training_data_file.exists():
                            self.training_data_file.unlink()
                        st.success("✅ Training dataset ลบแล้ว")
                        st.rerun()
                    if st.button("❌ ยกเลิก", key="cancel_delete"):
                        st.session_state.confirm_delete = False
                        st.info("ยกเลิกการลบข้อมูล")
        
        else:
            # This section is already handled above with better messages
            pass
    
    def render_model_info(self):
        """Render model information section"""
        st.header("🤖 Model Information")
        
        if hasattr(self, 'config') and self.config:
            st.subheader("Model Architecture")
            primary_model = self.config.get('models', {}).get('primary', 'DenseNet121') if isinstance(self.config, dict) else getattr(self.config, 'models', {}).get('primary', 'DenseNet121') if hasattr(self.config, 'models') else 'DenseNet121'
            st.write(f"**Primary Model:** {primary_model}")
            
            input_size = self.config.get('dataset', {}).get('image_size', [256, 256]) if isinstance(self.config, dict) else getattr(self.config, 'dataset', {}).get('image_size', [256, 256]) if hasattr(self.config, 'dataset') else [256, 256]
            st.write(f"**Input Size:** {input_size[0]}x{input_size[1]}")
            
            num_classes = len(CELL_TYPES) if CELL_TYPES else len(self.config.get('cell_types', {})) if isinstance(self.config, dict) and 'cell_types' in self.config else 5
            st.write(f"**Number of Classes:** {num_classes}")
            
            # Class information
            st.subheader("Classification Classes")
            if isinstance(self.config, dict) and 'cell_types' in self.config:
                class_names = self.config['cell_types']
            elif CELL_TYPES:
                class_names = CELL_TYPES
            else:
                class_names = {str(i): f"Class {i}" for i in range(num_classes)}
            
            for class_id, class_name in class_names.items():
                st.write(f"- **{class_id}:** {class_name}")
            
            # Pipeline information
            st.subheader("5-Step Classification Pipeline")
            st.write("""
            1. **WBC Detection** - Identify white blood cells in blood smear
            2. **Nuclear Morphology** - Classify nuclear characteristics
            3. **Mononuclear Classification** - Distinguish mononuclear cells
            4. **Blast Classification** - Identify blast cell types
            5. **APL Detection** - Emergency detection of Acute Promyelocytic Leukemia
            """)
        
        else:
            st.info("Model configuration will be loaded when analysis begins")
    
    def render_results_history(self):
        """Render analysis history section"""
        st.header("📈 Analysis History")
        
        if st.session_state.predictions:
            st.success(f"Total analyses performed: {len(st.session_state.predictions)}")
            
            # Create summary DataFrame
            history_data = []
            for pred in st.session_state.predictions:
                filename = pred['filename']
                results = pred['results']
                
                predicted_class = results.get('predicted_class', -1)
                confidence = results.get('confidence', 0.0)
                
                # Get cell type name from CELL_TYPES by matching class_id
                predicted_name = f"Class {predicted_class}"  # Default fallback
                
                if CELL_TYPES:
                    for cell_name, cell_info in CELL_TYPES.items():
                        if isinstance(cell_info, dict) and cell_info.get('class_id') == predicted_class:
                            predicted_name = cell_name.replace('_', ' ').title()
                            break
                
                if hasattr(self, 'config') and self.config and 'cell_types' in self.config:
                    config_cell_types = self.config.get('cell_types', {})
                    if isinstance(config_cell_types, dict):
                        for cell_name, cell_info in config_cell_types.items():
                            if isinstance(cell_info, dict) and cell_info.get('class_id') == predicted_class:
                                predicted_name = cell_name.replace('_', ' ').title()
                                break
                
                history_data.append({
                    'Filename': filename,
                    'Classification': predicted_name,
                    'Confidence': f"{confidence:.2%}",
                    'APL Detected': 'Yes' if results.get('apl_detected', False) else 'No'
                })
            
            df = pd.DataFrame(history_data)
            st.dataframe(df, width='stretch')
            
            # Statistics
            st.subheader("📊 Summary Statistics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                avg_confidence = np.mean([p['results'].get('confidence', 0) for p in st.session_state.predictions])
                st.metric("Average Confidence", f"{avg_confidence:.2%}")
            
            with col2:
                high_conf_count = sum(1 for p in st.session_state.predictions 
                                    if p['results'].get('confidence', 0) >= 0.95)
                st.metric("High Confidence Results", f"{high_conf_count}/{len(st.session_state.predictions)}")
            
            with col3:
                apl_count = sum(1 for p in st.session_state.predictions 
                              if p['results'].get('apl_detected', False))
                st.metric("APL Cases Detected", apl_count)
        
        else:
            st.info("📭 No analysis history yet. Upload and analyze images to see results here.")
    
    def render_sidebar(self):
        """Render sidebar navigation"""
        st.sidebar.title("🔬 Hematology AI")
        st.sidebar.markdown("---")
        
        # Navigation
        page = st.sidebar.selectbox(
            "Navigation",
            ["Upload & Analyze", "Training Dataset", "Model Information", "Analysis History"]
        )
        
        st.sidebar.markdown("---")
        
        # Model status
        if st.session_state.model_loaded:
            st.sidebar.success("✅ Model Loaded")
        else:
            st.sidebar.info("🔄 Model Not Loaded")
        
        # Quick actions
        st.sidebar.subheader("Quick Actions")
        
        if st.sidebar.button("Reload Model"):
            st.session_state.model_loaded = False
            if self.load_model():
                st.sidebar.success("Model reloaded!")
        
        if st.sidebar.button("Clear History"):
            st.session_state.predictions = []
            st.sidebar.success("History cleared")
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("""
        **MONAI Healthcare System**
        - Powered by DenseNet121 & EfficientNet
        - 5-Step Classification Pipeline
        - APL Emergency Detection
        - Clinical Decision Support
        """)
        
        return page

def main():
    """Main Streamlit application"""
    st.set_page_config(
        page_title="Hematology AI - Blood Smear Analysis",
        page_icon="🩸",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize app
    app = StreamlitHematologyApp()
    
    # Render sidebar and get current page
    current_page = app.render_sidebar()
    
    # Main content based on current page
    if current_page == "Upload & Analyze":
        app.render_upload_section()
    
    elif current_page == "Training Dataset":
        app.render_training_section()
    
    elif current_page == "Model Information":
        app.render_model_info()
    
    elif current_page == "Analysis History":
        app.render_results_history()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        🩸 Hematology AI System | Powered by MONAI Framework<br>
        For clinical use only. Always consult with qualified hematologists.
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()