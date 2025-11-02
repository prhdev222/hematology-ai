"""
Cloudinary Configuration and Helper Functions
For storing images with more free storage (25GB vs 1GB Supabase)
"""

import cloudinary
import cloudinary.uploader
import cloudinary.api
import os
from typing import Optional, Dict, Any
from dotenv import load_dotenv
import streamlit as st
from io import BytesIO

# Load environment variables
load_dotenv()

def initialize_cloudinary() -> bool:
    """Initialize Cloudinary configuration"""
    try:
        cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
        api_key = os.getenv("CLOUDINARY_API_KEY")
        api_secret = os.getenv("CLOUDINARY_API_SECRET")
        
        if not cloud_name or not api_key or not api_secret:
            return False
        
        cloudinary.config(
            cloud_name=cloud_name,
            api_key=api_key,
            api_secret=api_secret
        )
        
        return True
    except Exception as e:
        st.error(f"Error initializing Cloudinary: {str(e)}")
        return False

def upload_image_to_cloudinary(
    file_bytes: bytes,
    filename: str,
    folder: str = "hematology",
    public_id: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Upload image to Cloudinary
    
    Args:
        file_bytes: Image file bytes
        filename: Original filename
        folder: Folder path in Cloudinary
        public_id: Optional custom public ID
        
    Returns:
        Dictionary with url, public_id, format, bytes, etc.
    """
    try:
        if not initialize_cloudinary():
            return None
        
        # Generate public_id if not provided
        if not public_id:
            # Remove extension and sanitize
            from pathlib import Path
            public_id = Path(filename).stem.replace(" ", "_")
        
        # Upload to Cloudinary
        result = cloudinary.uploader.upload(
            file_bytes,
            folder=folder,
            public_id=public_id,
            resource_type="image",
            format="jpg",
            quality="auto",
            fetch_format="auto",
            transformation=[
                {"quality": "auto:good"},  # Auto optimize quality
                {"fetch_format": "auto"}   # Auto format (WebP if supported)
            ]
        )
        
        return {
            "url": result["secure_url"],
            "public_id": result["public_id"],
            "format": result.get("format", "jpg"),
            "bytes": result.get("bytes", 0),
            "width": result.get("width"),
            "height": result.get("height"),
            "created_at": result.get("created_at")
        }
    except Exception as e:
        st.error(f"Error uploading to Cloudinary: {str(e)}")
        return None

def upload_pil_image_to_cloudinary(
    image,
    filename: str,
    folder: str = "hematology",
    public_id: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """Upload PIL Image to Cloudinary"""
    try:
        # Convert PIL Image to bytes
        img_io = BytesIO()
        image.save(img_io, format='JPEG', quality=95)
        img_io.seek(0)
        file_bytes = img_io.getvalue()
        
        return upload_image_to_cloudinary(
            file_bytes=file_bytes,
            filename=filename,
            folder=folder,
            public_id=public_id
        )
    except Exception as e:
        st.error(f"Error converting PIL image: {str(e)}")
        return None

def delete_image_from_cloudinary(public_id: str) -> bool:
    """
    Delete image from Cloudinary
    
    Args:
        public_id: Public ID of the image to delete
        
    Returns:
        True if deleted successfully
    """
    try:
        if not initialize_cloudinary():
            return False
        
        result = cloudinary.uploader.destroy(public_id)
        return result.get("result") == "ok"
    except Exception as e:
        st.error(f"Error deleting from Cloudinary: {str(e)}")
        return False

def get_image_url(public_id: str, transformation: Optional[Dict] = None) -> Optional[str]:
    """
    Get optimized image URL from Cloudinary
    
    Args:
        public_id: Public ID of the image
        transformation: Optional transformation parameters
        
    Returns:
        Image URL
    """
    try:
        if not initialize_cloudinary():
            return None
        
        if transformation:
            url = cloudinary.CloudinaryImage(public_id).build_url(**transformation)
        else:
            url = cloudinary.CloudinaryImage(public_id).build_url()
        
        return url
    except Exception as e:
        st.error(f"Error getting image URL: {str(e)}")
        return None

def list_images_in_folder(folder: str = "hematology", max_results: int = 100) -> list:
    """
    List all images in a folder
    
    Args:
        folder: Folder path in Cloudinary
        max_results: Maximum number of results
        
    Returns:
        List of image metadata
    """
    try:
        if not initialize_cloudinary():
            return []
        
        result = cloudinary.api.resources(
            type="upload",
            prefix=folder,
            max_results=max_results
        )
        
        return result.get("resources", [])
    except Exception as e:
        st.error(f"Error listing images: {str(e)}")
        return []

def get_storage_usage() -> Optional[Dict[str, Any]]:
    """
    Get Cloudinary storage usage statistics
    
    Returns:
        Dictionary with storage usage info
    """
    try:
        if not initialize_cloudinary():
            return None
        
        result = cloudinary.api.usage()
        
        return {
            "storage_used": result.get("storage", {}).get("used", 0),
            "storage_limit": result.get("storage", {}).get("limit", 0),
            "bandwidth_used": result.get("bandwidth", {}).get("used", 0),
            "bandwidth_limit": result.get("bandwidth", {}).get("limit", 0),
            "transformations_used": result.get("transformations", {}).get("used", 0),
            "transformations_limit": result.get("transformations", {}).get("limit", 0)
        }
    except Exception as e:
        st.error(f"Error getting usage stats: {str(e)}")
        return None

