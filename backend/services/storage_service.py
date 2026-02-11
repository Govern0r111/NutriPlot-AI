"""
Storage Service - Image Upload and Management

This module handles all file storage operations including:
- Image upload to Supabase Storage
- Thumbnail generation
- File URL retrieval
- Error handling and retries
"""

import io
import uuid
import time
from typing import Optional, Tuple, BinaryIO
from pathlib import Path
from PIL import Image
import logging

from config import settings
from utils.supabase_client import get_supabase_client
from utils.retry import retry_storage_upload

logger = logging.getLogger(__name__)


class StorageService:
    """Service class for file storage operations"""
    
    # Supported image formats
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
    
    # Thumbnail configuration
    THUMBNAIL_SIZE = (300, 300)
    THUMBNAIL_QUALITY = 85
    
    # Retry configuration
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
    
    @staticmethod
    def _get_file_extension(filename: str) -> str:
        """
        Extract file extension from filename
        
        Args:
            filename: Original filename
            
        Returns:
            File extension with dot (e.g., '.jpg')
        """
        return Path(filename).suffix.lower()
    
    @staticmethod
    def _validate_image(filename: str) -> bool:
        """
        Validate image file extension
        
        Args:
            filename: Original filename
            
        Returns:
            True if valid image format
            
        Raises:
            ValueError: If invalid file format
        """
        ext = StorageService._get_file_extension(filename)
        
        if ext not in StorageService.ALLOWED_EXTENSIONS:
            raise ValueError(
                f"Invalid file format '{ext}'. "
                f"Allowed formats: {', '.join(StorageService.ALLOWED_EXTENSIONS)}"
            )
        
        return True
    
    @staticmethod
    def _generate_unique_filename(original_filename: str) -> str:
        """
        Generate unique filename using UUID
        
        Args:
            original_filename: Original filename with extension
            
        Returns:
            Unique filename: {uuid}{extension}
        """
        ext = StorageService._get_file_extension(original_filename)
        unique_id = uuid.uuid4()
        return f"{unique_id}{ext}"
    
    @staticmethod
    async def upload_image(
        file_data: bytes,
        filename: str,
        user_id: str,
        bucket_name: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Upload image to Supabase Storage
        
        Args:
            file_data: Image file bytes
            filename: Original filename
            user_id: User ID for organizing files
            bucket_name: Optional bucket name (defaults to STORAGE_BUCKET_SCANS)
            
        Returns:
            Tuple of (unique_filename, public_url)
            
        Raises:
            ValueError: If invalid file format
            Exception: If upload fails after retries
        """
        # Validate image
        StorageService._validate_image(filename)
        
        # Generate unique filename
        unique_filename = StorageService._generate_unique_filename(filename)
        
        # Add user_id prefix for organization
        file_path = f"{user_id}/{unique_filename}"
        
        # Get bucket name
        if bucket_name is None:
            bucket_name = settings.STORAGE_BUCKET_SCANS
        
        # Get Supabase client
        supabase = get_supabase_client()
        
        # Upload with retry logic
        last_error = None
        for attempt in range(StorageService.MAX_RETRIES):
            try:
                logger.info(
                    f"Uploading image (attempt {attempt + 1}/{StorageService.MAX_RETRIES}): "
                    f"{file_path} to bucket '{bucket_name}'"
                )
                
                # Upload to Supabase Storage
                response = supabase.storage.from_(bucket_name).upload(
                    path=file_path,
                    file=file_data,
                    file_options={
                        "content-type": f"image/{StorageService._get_file_extension(filename)[1:]}",
                        "cache-control": "3600",
                        "upsert": "false"  # Don't overwrite existing files
                    }
                )
                
                # Get public URL
                public_url = supabase.storage.from_(bucket_name).get_public_url(file_path)
                
                logger.info(f"✅ Image uploaded successfully: {file_path}")
                
                return unique_filename, public_url
                
            except Exception as e:
                last_error = e
                logger.warning(
                    f"Upload attempt {attempt + 1} failed: {str(e)}"
                )
                
                if attempt < StorageService.MAX_RETRIES - 1:
                    time.sleep(StorageService.RETRY_DELAY * (attempt + 1))
                    continue
        
        # All retries failed
        logger.error(f"❌ Image upload failed after {StorageService.MAX_RETRIES} attempts")
        raise Exception(f"Failed to upload image: {str(last_error)}")
    
    @staticmethod
    async def generate_thumbnail(
        file_data: bytes,
        filename: str,
        user_id: str
    ) -> Tuple[str, str]:
        """
        Generate and upload thumbnail image
        
        Args:
            file_data: Original image file bytes
            filename: Original filename
            user_id: User ID for organizing files
            
        Returns:
            Tuple of (thumbnail_filename, thumbnail_url)
            
        Raises:
            Exception: If thumbnail generation or upload fails
        """
        try:
            # Open image
            img = Image.open(io.BytesIO(file_data))
            
            # Convert RGBA to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Calculate thumbnail size maintaining aspect ratio
            img.thumbnail(StorageService.THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
            
            # Create new image with padding to exact size
            thumb = Image.new('RGB', StorageService.THUMBNAIL_SIZE, (255, 255, 255))
            
            # Center the thumbnail
            offset = (
                (StorageService.THUMBNAIL_SIZE[0] - img.size[0]) // 2,
                (StorageService.THUMBNAIL_SIZE[1] - img.size[1]) // 2
            )
            thumb.paste(img, offset)
            
            # Save to bytes
            thumb_bytes = io.BytesIO()
            thumb.save(
                thumb_bytes,
                format='JPEG',
                quality=StorageService.THUMBNAIL_QUALITY,
                optimize=True
            )
            thumb_bytes.seek(0)
            
            logger.info(
                f"Generated thumbnail: {img.size} -> {StorageService.THUMBNAIL_SIZE}"
            )
            
            # Upload thumbnail
            thumbnail_filename, thumbnail_url = await StorageService.upload_image(
                file_data=thumb_bytes.getvalue(),
                filename=filename,
                user_id=user_id,
                bucket_name=settings.STORAGE_BUCKET_THUMBNAILS
            )
            
            return thumbnail_filename, thumbnail_url
            
        except Exception as e:
            logger.error(f"❌ Thumbnail generation failed: {str(e)}")
            raise Exception(f"Failed to generate thumbnail: {str(e)}")
    
    @staticmethod
    async def upload_scan_image(
        file_data: bytes,
        filename: str,
        user_id: str
    ) -> dict:
        """
        Upload scan image and generate thumbnail
        
        This is a convenience method that combines image upload and thumbnail generation.
        
        Args:
            file_data: Image file bytes
            filename: Original filename
            user_id: User ID
            
        Returns:
            Dictionary with:
            - image_filename: Unique filename of uploaded image
            - image_url: Public URL of uploaded image
            - thumbnail_filename: Unique filename of thumbnail
            - thumbnail_url: Public URL of thumbnail
            
        Raises:
            ValueError: If invalid file format
            Exception: If upload or thumbnail generation fails
        """
        logger.info(f"📤 Starting scan image upload for user {user_id}: {filename}")
        
        try:
            # Upload original image
            image_filename, image_url = await StorageService.upload_image(
                file_data=file_data,
                filename=filename,
                user_id=user_id
            )
            
            # Generate and upload thumbnail
            thumbnail_filename, thumbnail_url = await StorageService.generate_thumbnail(
                file_data=file_data,
                filename=filename,
                user_id=user_id
            )
            
            result = {
                "image_filename": image_filename,
                "image_url": image_url,
                "thumbnail_filename": thumbnail_filename,
                "thumbnail_url": thumbnail_url
            }
            
            logger.info(f"✅ Scan image upload complete: {image_filename}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Scan image upload failed: {str(e)}")
            raise
    
    @staticmethod
    async def delete_image(
        filename: str,
        user_id: str,
        bucket_name: Optional[str] = None
    ) -> bool:
        """
        Delete image from Supabase Storage
        
        Args:
            filename: Filename to delete
            user_id: User ID
            bucket_name: Optional bucket name
            
        Returns:
            True if deleted successfully
        """
        try:
            file_path = f"{user_id}/{filename}"
            
            if bucket_name is None:
                bucket_name = settings.STORAGE_BUCKET_SCANS
            
            supabase = get_supabase_client()
            
            supabase.storage.from_(bucket_name).remove([file_path])
            
            logger.info(f"🗑️  Deleted image: {file_path} from bucket '{bucket_name}'")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to delete image {filename}: {str(e)}")
            return False
    
    @staticmethod
    def get_image_info(file_data: bytes) -> dict:
        """
        Get image information (dimensions, format, size)
        
        Args:
            file_data: Image file bytes
            
        Returns:
            Dictionary with image info
        """
        try:
            img = Image.open(io.BytesIO(file_data))
            
            return {
                "width": img.width,
                "height": img.height,
                "format": img.format,
                "mode": img.mode,
                "size_bytes": len(file_data),
                "size_kb": round(len(file_data) / 1024, 2),
                "size_mb": round(len(file_data) / (1024 * 1024), 2)
            }
            
        except Exception as e:
            logger.error(f"Failed to get image info: {str(e)}")
            return {}


# Backward compatibility - function-based API
async def upload_image(file_data: bytes, filename: str, user_id: str) -> Tuple[str, str]:
    """Upload image (backward compatibility wrapper)"""
    return await StorageService.upload_image(file_data, filename, user_id)


async def generate_thumbnail(file_data: bytes, filename: str, user_id: str) -> Tuple[str, str]:
    """Generate thumbnail (backward compatibility wrapper)"""
    return await StorageService.generate_thumbnail(file_data, filename, user_id)


async def upload_scan_image(file_data: bytes, filename: str, user_id: str) -> dict:
    """Upload scan image with thumbnail (backward compatibility wrapper)"""
    return await StorageService.upload_scan_image(file_data, filename, user_id)
