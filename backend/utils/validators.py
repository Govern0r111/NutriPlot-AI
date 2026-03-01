"""
Input Validation Utilities
Validators for coordinates, field names, images, and user input
"""
import re
from typing import Tuple, Optional
from pathlib import Path
from PIL import Image
import io

from utils.exceptions import ValidationError


# ============================================================================
# COORDINATE VALIDATION
# ============================================================================

def validate_latitude(lat: float, field_name: str = "latitude") -> float:
    """
    Validate latitude is within valid range
    
    Args:
        lat: Latitude value
        field_name: Name of field for error message
        
    Returns:
        Validated latitude
        
    Raises:
        ValidationError: If latitude out of range
    """
    if not -90 <= lat <= 90:
        raise ValidationError(
            f"Invalid {field_name}: {lat}. Must be between -90 and 90.",
            details={"field": field_name, "value": lat, "min": -90, "max": 90}
        )
    return lat


def validate_longitude(lng: float, field_name: str = "longitude") -> float:
    """
    Validate longitude is within valid range
    
    Args:
        lng: Longitude value
        field_name: Name of field for error message
        
    Returns:
        Validated longitude
        
    Raises:
        ValidationError: If longitude out of range
    """
    if not -180 <= lng <= 180:
        raise ValidationError(
            f"Invalid {field_name}: {lng}. Must be between -180 and 180.",
            details={"field": field_name, "value": lng, "min": -180, "max": 180}
        )
    return lng


def validate_coordinates(lat: float, lng: float) -> Tuple[float, float]:
    """
    Validate both latitude and longitude
    
    Args:
        lat: Latitude value
        lng: Longitude value
        
    Returns:
        Tuple of (validated_lat, validated_lng)
        
    Raises:
        ValidationError: If either coordinate out of range
    """
    validate_latitude(lat)
    validate_longitude(lng)
    return lat, lng


def validate_polygon_coordinates(coordinates: list) -> list:
    """
    Validate polygon coordinate list
    
    Args:
        coordinates: List of [lng, lat] pairs
        
    Returns:
        Validated coordinates
        
    Raises:
        ValidationError: If coordinates invalid
    """
    if not isinstance(coordinates, list):
        raise ValidationError(
            "Coordinates must be a list",
            details={"type_received": type(coordinates).__name__}
        )
    
    if len(coordinates) < 3:
        raise ValidationError(
            f"Polygon must have at least 3 points, got {len(coordinates)}",
            details={"count": len(coordinates), "minimum": 3}
        )
    
    # Validate each coordinate pair
    for i, coord in enumerate(coordinates):
        if not isinstance(coord, (list, tuple)) or len(coord) != 2:
            raise ValidationError(
                f"Each coordinate must be [lng, lat], got {coord} at index {i}",
                details={"index": i, "value": coord}
            )
        
        lng, lat = coord
        
        # Validate types
        if not isinstance(lng, (int, float)) or not isinstance(lat, (int, float)):
            raise ValidationError(
                f"Coordinates must be numeric, got {type(lng).__name__}, {type(lat).__name__} at index {i}",
                details={"index": i, "lng_type": type(lng).__name__, "lat_type": type(lat).__name__}
            )
        
        # Validate ranges
        validate_latitude(lat, f"coordinates[{i}][1]")
        validate_longitude(lng, f"coordinates[{i}][0]")
    
    return coordinates


# ============================================================================
# STRING VALIDATION
# ============================================================================

def validate_field_name(name: str, max_length: int = 100) -> str:
    """
    Validate field name
    
    Args:
        name: Field name
        max_length: Maximum allowed length
        
    Returns:
        Validated and sanitized name
        
    Raises:
        ValidationError: If name invalid
    """
    if not name or not isinstance(name, str):
        raise ValidationError(
            "Field name is required and must be a string",
            details={"value": name}
        )
    
    # Strip whitespace
    name = name.strip()
    
    if len(name) == 0:
        raise ValidationError(
            "Field name cannot be empty",
            details={"value": name}
        )
    
    if len(name) > max_length:
        raise ValidationError(
            f"Field name too long: {len(name)} characters (max: {max_length})",
            details={"length": len(name), "max_length": max_length}
        )
    
    # Check for allowed characters (letters, numbers, spaces, hyphens, underscores,
    # dots, commas, apostrophes, parentheses — common in real field names)
    if not re.match(r"^[a-zA-Z0-9\s\-_.,'()&/]+$", name):
        raise ValidationError(
            "Field name contains invalid characters. "
            "Letters, numbers, spaces and common punctuation ( - _ . , ' ( ) & / ) are allowed.",
            details={"value": name}
        )
    
    return name


def sanitize_string(text: str, max_length: Optional[int] = None, allow_html: bool = False) -> str:
    """
    Sanitize user input string (Phase 13.3: Enhanced sanitization)
    
    Args:
        text: Input text
        max_length: Optional maximum length
        allow_html: If False (default), strips all HTML tags
        
    Returns:
        Sanitized string
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    # Remove null bytes and other control characters (Phase 13.3)
    text = text.replace('\x00', '')
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
    
    # Strip HTML tags unless explicitly allowed (Phase 13.3: XSS prevention)
    if not allow_html:
        # Remove script tags and content
        text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
        # Remove style tags and content
        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.IGNORECASE | re.DOTALL)
        # Remove all other HTML tags
        text = re.sub(r'<[^>]*>', '', text)
        # Decode HTML entities
        text = text.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
        text = text.replace('&quot;', '"').replace('&#39;', "'")
    
    # Remove potential SQL injection patterns (Phase 13.3)
    dangerous_patterns = [
        r'(\bOR\b.*?=.*?)|(\bAND\b.*?=.*?)',  # OR/AND injection
        r'(;|\||&)\s*(DROP|DELETE|INSERT|UPDATE|CREATE|ALTER)\b',  # SQL commands
        r'--|\#|\/\*|\*\/',  # SQL comments
    ]
    for pattern in dangerous_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Truncate if needed
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text


def validate_crop_type(crop_type: str) -> str:
    """
    Validate crop type
    
    Args:
        crop_type: Crop type name
        
    Returns:
        Validated crop type
        
    Raises:
        ValidationError: If crop type invalid
    """
    if not crop_type or not isinstance(crop_type, str):
        raise ValidationError(
            "Crop type is required",
            details={"value": crop_type}
        )
    
    crop_type = crop_type.strip()
    
    if len(crop_type) == 0:
        raise ValidationError("Crop type cannot be empty")
    
    if len(crop_type) > 50:
        raise ValidationError(
            f"Crop type too long: {len(crop_type)} characters (max: 50)",
            details={"length": len(crop_type)}
        )
    
    # Allow only letters, spaces, and hyphens
    if not re.match(r'^[a-zA-Z\s\-]+$', crop_type):
        raise ValidationError(
            "Crop type contains invalid characters. Only letters, spaces, and hyphens allowed.",
            details={"value": crop_type}
        )
    
    return crop_type


# ============================================================================
# FILE VALIDATION
# ============================================================================

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png'}
ALLOWED_IMAGE_MIMES = {'image/jpeg', 'image/png'}
MAX_IMAGE_SIZE_MB = 10
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024

# Magic numbers (file signatures) for image validation (Phase 13.3)
IMAGE_MAGIC_NUMBERS = {
    b'\xff\xd8\xff': 'jpeg',  # JPEG
    b'\x89PNG\r\n\x1a\n': 'png',  # PNG
}


def validate_file_magic_number(file_data: bytes) -> Optional[str]:
    """
    Validate file using magic numbers (file signature) (Phase 13.3)
    
    This prevents malicious files with renamed extensions from passing validation.
    
    Args:
        file_data: File content bytes
        
    Returns:
        File type if valid image, None otherwise
    """
    for magic, file_type in IMAGE_MAGIC_NUMBERS.items():
        if file_data.startswith(magic):
            return file_type
    return None


def validate_image_file(
    file_data: bytes,
    filename: str,
    max_size_mb: int = MAX_IMAGE_SIZE_MB
) -> Tuple[bytes, str]:
    """
    Validate uploaded image file (Phase 13.3: Enhanced with magic number check)
    
    Args:
        file_data: File content bytes
        filename: Original filename
        max_size_mb: Maximum file size in MB
        
    Returns:
        Tuple of (validated_data, validated_filename)
        
    Raises:
        ValidationError: If file invalid
    """
    # Validate size
    file_size = len(file_data)
    max_size_bytes = max_size_mb * 1024 * 1024
    
    if file_size == 0:
        raise ValidationError(
            "Image file is empty",
            details={"size": 0}
        )
    
    if file_size > max_size_bytes:
        raise ValidationError(
            f"Image file too large: {file_size / 1024 / 1024:.2f}MB (max: {max_size_mb}MB)",
            details={
                "size_bytes": file_size,
                "size_mb": round(file_size / 1024 / 1024, 2),
                "max_mb": max_size_mb
            }
        )
    
    # Phase 13.3: Validate file using magic numbers (prevents renamed malicious files)
    detected_type = validate_file_magic_number(file_data)
    if not detected_type:
        raise ValidationError(
            "File is not a valid image. Only JPEG and PNG images are allowed.",
            details={"hint": "File may have wrong extension or be corrupted"}
        )
    
    # Validate file extension
    file_ext = Path(filename).suffix.lower()
    
    if file_ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            f"Invalid image file type: {file_ext}. Only JPEG and PNG allowed.",
            details={
                "extension": file_ext,
                "allowed": list(ALLOWED_IMAGE_EXTENSIONS)
            }
        )
    
    # Validate actual image content (not just extension and magic number)
    try:
        image = Image.open(io.BytesIO(file_data))
        
        # Verify it's actually an image
        image.verify()
        
        # Check format matches detected type (Phase 13.3: Double verification)
        if image.format.lower() not in ['jpeg', 'png']:
            raise ValidationError(
                f"Invalid image format: {image.format}. Only JPEG and PNG supported.",
                details={"format": image.format}
            )
        
        # Verify format matches magic number detection
        if detected_type == 'jpeg' and image.format.lower() != 'jpeg':
            raise ValidationError(
                f"File signature indicates JPEG but PIL detected {image.format}",
                details={"magic_type": detected_type, "pil_format": image.format}
            )
        
        # Reopen for additional checks (verify() closes the file)
        image = Image.open(io.BytesIO(file_data))
        
        # Check dimensions (reasonable limits)
        width, height = image.size
        
        if width < 100 or height < 100:
            raise ValidationError(
                f"Image too small: {width}x{height}. Minimum 100x100 pixels.",
                details={"width": width, "height": height, "min": 100}
            )
        
        if width > 10000 or height > 10000:
            raise ValidationError(
                f"Image too large: {width}x{height}. Maximum 10000x10000 pixels.",
                details={"width": width, "height": height, "max": 10000}
            )
        
        # Phase 13.3: Additional security - check for embedded scripts or suspicious data
        # Reject images with excessive metadata that might contain exploits
        if hasattr(image, 'info') and len(str(image.info)) > 10000:
            raise ValidationError(
                "Image contains excessive metadata and may be malicious",
                details={"metadata_size": len(str(image.info))}
            )
        
    except ValidationError:
        raise  # Re-raise our validation errors
    except Exception as e:
        raise ValidationError(
            f"Invalid or corrupted image file: {str(e)}",
            details={"error": str(e)}
        )
    
    return file_data, validate_filename(filename)


def validate_filename(filename: str) -> str:
    """
    Validate and sanitize filename to prevent path traversal
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
        
    Raises:
        ValidationError: If filename invalid
    """
    if not filename or not isinstance(filename, str):
        raise ValidationError(
            "Filename is required",
            details={"value": filename}
        )
    
    # Get base filename (no path)
    filename = Path(filename).name
    
    if not filename:
        raise ValidationError("Invalid filename")
    
    # Check for path traversal attempts
    if '..' in filename or '/' in filename or '\\' in filename:
        raise ValidationError(
            "Filename contains invalid characters",
            details={"filename": filename}
        )
    
    # Check length
    if len(filename) > 255:
        raise ValidationError(
            f"Filename too long: {len(filename)} characters (max: 255)",
            details={"length": len(filename)}
        )
    
    # Sanitize: remove special characters except . - _
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    
    return filename


# ============================================================================
# NUMERIC VALIDATION
# ============================================================================

def validate_positive_number(value: float, field_name: str = "value") -> float:
    """
    Validate number is positive
    
    Args:
        value: Number to validate
        field_name: Field name for error message
        
    Returns:
        Validated value
        
    Raises:
        ValidationError: If value not positive
    """
    if not isinstance(value, (int, float)):
        raise ValidationError(
            f"{field_name} must be a number",
            details={"field": field_name, "type": type(value).__name__}
        )
    
    if value <= 0:
        raise ValidationError(
            f"{field_name} must be positive, got {value}",
            details={"field": field_name, "value": value}
        )
    
    return value


def validate_range(
    value: float,
    min_val: float,
    max_val: float,
    field_name: str = "value"
) -> float:
    """
    Validate number is within range
    
    Args:
        value: Number to validate
        min_val: Minimum allowed value (inclusive)
        max_val: Maximum allowed value (inclusive)
        field_name: Field name for error message
        
    Returns:
        Validated value
        
    Raises:
        ValidationError: If value out of range
    """
    if not isinstance(value, (int, float)):
        raise ValidationError(
            f"{field_name} must be a number",
            details={"field": field_name, "type": type(value).__name__}
        )
    
    if not min_val <= value <= max_val:
        raise ValidationError(
            f"{field_name} must be between {min_val} and {max_val}, got {value}",
            details={
                "field": field_name,
                "value": value,
                "min": min_val,
                "max": max_val
            }
        )
    
    return value
