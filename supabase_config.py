"""
Supabase Configuration and Helper Functions
For Hugging Face Spaces Deployment
"""

import os
from typing import Optional, Dict, List, Any
from pathlib import Path
from supabase import create_client, Client
from dotenv import load_dotenv
import streamlit as st

# Load environment variables
load_dotenv()

def get_supabase_client() -> Optional[Client]:
    """Initialize and return Supabase client"""
    try:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        
        if not supabase_url or not supabase_key:
            return None
        
        return create_client(supabase_url, supabase_key)
    except Exception as e:
        st.error(f"Error connecting to Supabase: {str(e)}")
        return None

def upload_image_to_supabase(
    file_bytes: bytes,
    filename: str,
    bucket_name: str = "images"
) -> Optional[Dict[str, Any]]:
    """Upload image to Supabase Storage"""
    try:
        supabase = get_supabase_client()
        if not supabase:
            return None
        
        # Upload file to storage
        file_path = f"uploads/{filename}"
        result = supabase.storage.from_(bucket_name).upload(
            file_path,
            file_bytes,
            file_options={"content-type": "image/jpeg"}
        )
        
        if result:
            # Get public URL
            url_result = supabase.storage.from_(bucket_name).get_public_url(file_path)
            
            return {
                "path": file_path,
                "url": url_result
            }
        
        return None
    except Exception as e:
        st.error(f"Error uploading to Supabase: {str(e)}")
        return None

def save_image_metadata_to_db(
    filename: str,
    original_name: str,
    file_size: int,
    storage_path: str,
    storage_url: str
) -> Optional[str]:
    """Save image metadata to Supabase database"""
    try:
        supabase = get_supabase_client()
        if not supabase:
            return None
        
        result = supabase.table("images").insert({
            "filename": filename,
            "original_name": original_name,
            "file_size": file_size,
            "storage_path": storage_path,
            "storage_url": storage_url
        }).execute()
        
        if result.data and len(result.data) > 0:
            return result.data[0]["id"]
        
        return None
    except Exception as e:
        st.error(f"Error saving image metadata: {str(e)}")
        return None

def save_training_data_to_db(
    image_id: str,
    filename: str,
    label: int,
    label_name: str,
    label_display: str,
    ai_prediction: Optional[int] = None,
    ai_confidence: Optional[float] = None,
    image_url: Optional[str] = None
) -> Optional[str]:
    """Save training data to Supabase database"""
    try:
        supabase = get_supabase_client()
        if not supabase:
            return None
        
        result = supabase.table("training_data").insert({
            "image_id": image_id,
            "filename": filename,
            "label": label,
            "label_name": label_name,
            "label_display": label_display,
            "ai_prediction": ai_prediction,
            "ai_confidence": ai_confidence,
            "image_url": image_url
        }).execute()
        
        if result.data and len(result.data) > 0:
            return result.data[0]["id"]
        
        return None
    except Exception as e:
        st.error(f"Error saving training data: {str(e)}")
        return None

def get_training_data_from_db() -> List[Dict[str, Any]]:
    """Get all training data from Supabase database"""
    try:
        supabase = get_supabase_client()
        if not supabase:
            return []
        
        result = supabase.table("training_data").select("*").order("created_at", desc=True).execute()
        
        if result.data:
            return result.data
        
        return []
    except Exception as e:
        st.error(f"Error loading training data: {str(e)}")
        return []

def save_prediction_to_db(
    image_id: str,
    predicted_class: int,
    confidence: float,
    probabilities: Dict[str, float],
    step_results: Dict[str, Any],
    apl_detected: bool = False
) -> Optional[str]:
    """Save prediction result to Supabase database"""
    try:
        supabase = get_supabase_client()
        if not supabase:
            return None
        
        result = supabase.table("predictions").insert({
            "image_id": image_id,
            "predicted_class": predicted_class,
            "confidence": confidence,
            "probabilities": probabilities,
            "step_results": step_results,
            "apl_detected": apl_detected
        }).execute()
        
        if result.data and len(result.data) > 0:
            return result.data[0]["id"]
        
        return None
    except Exception as e:
        st.error(f"Error saving prediction: {str(e)}")
        return None

def get_storage_bucket_name() -> str:
    """Get storage bucket name from environment"""
    return os.getenv("SUPABASE_STORAGE_BUCKET", "images")

