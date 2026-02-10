# Phase 7.1, 7.2 & 7.3 Complete - Image Storage Integration Guide

## 📋 Overview
Phase 7.1 (Supabase Storage Setup), 7.2 (Image Upload Functions), and 7.3 (Thumbnail Generation) are complete! You now have a full-featured image storage system integrated with Supabase Storage.

---

## ✅ What Was Created

### **Phase 7.1 - Supabase Storage Setup** ✓
- **File**: `backend/services/storage_service.py`
- **Features**:
  - ✅ Initialize Supabase client for storage
  - ✅ Bucket configuration (leaf-scans, leaf-thumbnails)
  - ✅ Authentication integration with Supabase
  - ✅ File organization by user_id

### **Phase 7.2 - Image Upload Functions** ✓
- **Methods**:
  - `upload_image()` - Upload image to Supabase Storage
  - `_generate_unique_filename()` - UUID-based unique filenames
  - `_validate_image()` - File format validation
  - `get_image_info()` - Extract image metadata
  - `delete_image()` - Delete from storage

**Features**:
- ✅ Generate unique filename (UUID + extension)
- ✅ Upload to Supabase storage bucket
- ✅ Get public URL automatically
- ✅ Handle upload errors gracefully
- ✅ Implement retry logic (3 attempts with exponential backoff)
- ✅ Validate file formats (.jpg, .jpeg, .png, .webp)

### **Phase 7.3 - Thumbnail Generation** ✓
- **Methods**:
  - `generate_thumbnail()` - Create and upload thumbnail
  - `upload_scan_image()` - Complete workflow (image + thumbnail)

**Features**:
- ✅ Resize image to 300x300 using Pillow
- ✅ Maintain aspect ratio with padding
- ✅ Center thumbnails on white background
- ✅ Convert RGBA to RGB automatically
- ✅ Upload thumbnail to separate bucket
- ✅ Return thumbnail URL
- ✅ JPEG optimization (quality 85)

---

## 🗂️ File Structure

```
backend/
├── services/
│   ├── storage_service.py  # Image storage service ✓ NEW
│   ├── field_service.py    # Field management ✓
│   └── auth_service.py     # Authentication ✓
├── utils/
│   └── supabase_client.py  # Supabase connection ✓
├── config.py               # Storage bucket config ✓
└── test_storage.py         # Storage tests ✓ NEW
```

---

## 🚀 Step-by-Step Setup Guide

### **Step 1: Create Storage Buckets in Supabase Dashboard**

1. **Login to Supabase Dashboard**: https://app.supabase.com
2. **Select your project**
3. **Go to Storage** (left sidebar)
4. **Create first bucket**:
   - Click "New bucket"
   - Name: `leaf-scans`
   - Public bucket: **✓ YES** (check this!)
   - Click "Create bucket"

5. **Create second bucket**:
   - Click "New bucket"
   - Name: `leaf-thumbnails`
   - Public bucket: **✓ YES** (check this!)
   - Click "Create bucket"

**Important**: Both buckets MUST be set to **public** so image URLs work without authentication.

---

### **Step 2: Configure Bucket Policies (Optional - for more security)**

If you want to restrict uploads to authenticated users only:

1. **Go to Storage** → **Policies**
2. **For `leaf-scans` bucket**:
   - Click "New policy"
   - Enable: INSERT for authenticated users
   - Enable: SELECT for all (public read)
   - Enable: DELETE for authenticated users (own files)

3. **Repeat for `leaf-thumbnails` bucket**

**For testing, you can skip this and keep buckets fully public.**

---

### **Step 3: Verify Environment Variables**

Check your `.env` file has Supabase credentials:

```bash
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-here
SUPABASE_SERVICE_KEY=your-service-role-key-here

# Storage Configuration (already in config.py)
STORAGE_BUCKET_SCANS=leaf-scans
STORAGE_BUCKET_THUMBNAILS=leaf-thumbnails
```

**Get your keys from**:
- Supabase Dashboard → Settings → API
- `SUPABASE_URL`: Project URL
- `SUPABASE_KEY`: `anon` `public` key
- `SUPABASE_SERVICE_KEY`: `service_role` `secret` key

---

### **Step 4: Test Storage Integration**

Run the test script to verify everything works:

```powershell
cd "c:\Users\Chintu\Downloads\NutriPlot-AI-main (1)\NutriPlot-AI-main\backend"

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run storage test
python test_storage.py
```

**Expected Output**:
```
============================================================
🧪 Testing Supabase Storage Integration
============================================================

📋 Configuration Check:
  - Supabase URL: https://your-project.supabase...
  - Supabase Key: ✓ SET
  - Scans Bucket: leaf-scans
  - Thumbnails Bucket: leaf-thumbnails

🎨 Creating test image...
  - Created test image: 45234 bytes

📊 Image Information:
  - width: 800
  - height: 600
  - format: JPEG
  - mode: RGB
  - size_bytes: 45234
  - size_kb: 44.17
  - size_mb: 0.04

✅ Testing file validation...
  - Valid image format: test.jpg ✓
  - Correctly rejected invalid format: Invalid file format '.txt'... ✓

🔤 Testing filename generation...
  - Generated: 550e8400-e29b-41d4-a716-446655440000.jpg

📤 Testing image upload...
  ✅ Upload successful!
  - Filename: 550e8400-e29b-41d4-a716-446655440000.jpg
  - URL: https://your-project.supabase.co/storage/v1/object/public/leaf-scans/test-user-123/550e8400-e29b-41d4-a716-446655440000.jpg

🖼️  Testing thumbnail generation...
  ✅ Thumbnail generated!
  - Filename: 123e4567-e89b-12d3-a456-426614174000.jpg
  - URL: https://your-project.supabase.co/storage/v1/object/public/leaf-thumbnails/...

📸 Testing complete scan upload...
  ✅ Complete upload successful!
  - Image: abc12345-6789-4def-9012-3456789abcde.jpg
  - Image URL: https://...
  - Thumbnail: def45678-90ab-4cde-f012-34567890abcd.jpg
  - Thumbnail URL: https://...

🗑️  Testing file deletion...
  ✅ File deleted successfully

============================================================
✅ All storage tests passed!
============================================================

📝 Next steps:
  1. Check your Supabase Dashboard to see uploaded files
  2. Verify bucket permissions are set correctly
  3. Test with real scan images in your application
```

---

### **Step 5: Verify Files in Supabase Dashboard**

1. **Go to Supabase Dashboard** → Storage
2. **Check `leaf-scans` bucket**:
   - You should see folder: `test-user-123/`
   - No files (test script cleans up)

3. **Check `leaf-thumbnails` bucket**:
   - Same structure
   - Files are deleted after test

**If test passed, storage is working correctly!** ✅

---

## 💻 Usage Examples

### **Example 1: Upload Image in API Endpoint**

```python
from fastapi import APIRouter, UploadFile, File, Depends
from services.storage_service import StorageService
from utils.auth_middleware import get_current_user
from models import User

router = APIRouter()

@router.post("/upload-test")
async def upload_test_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """Test image upload endpoint"""
    
    # Read file data
    file_data = await file.read()
    
    # Upload image and generate thumbnail
    result = await StorageService.upload_scan_image(
        file_data=file_data,
        filename=file.filename,
        user_id=current_user.id
    )
    
    return {
        "message": "Image uploaded successfully",
        "image_url": result['image_url'],
        "thumbnail_url": result['thumbnail_url']
    }
```

### **Example 2: Upload Image Only (No Thumbnail)**

```python
from services.storage_service import StorageService

# Upload just the image
filename, url = await StorageService.upload_image(
    file_data=image_bytes,
    filename="leaf_scan.jpg",
    user_id="user-123"
)

print(f"Uploaded: {url}")
```

### **Example 3: Generate Thumbnail Only**

```python
from services.storage_service import StorageService

# Generate and upload thumbnail
thumb_filename, thumb_url = await StorageService.generate_thumbnail(
    file_data=image_bytes,
    filename="leaf_scan.jpg",
    user_id="user-123"
)

print(f"Thumbnail: {thumb_url}")
```

### **Example 4: Complete Scan Upload (Recommended)**

```python
from services.storage_service import StorageService

# Upload both image and thumbnail in one call
result = await StorageService.upload_scan_image(
    file_data=image_bytes,
    filename="leaf_scan.jpg",
    user_id="user-123"
)

# Use results
image_url = result['image_url']          # Full-size image
thumbnail_url = result['thumbnail_url']   # 300x300 thumbnail
```

### **Example 5: Get Image Information**

```python
from services.storage_service import StorageService

# Get image metadata
info = StorageService.get_image_info(image_bytes)

print(f"Dimensions: {info['width']} x {info['height']}")
print(f"Format: {info['format']}")
print(f"Size: {info['size_mb']} MB")
```

### **Example 6: Delete Image**

```python
from services.storage_service import StorageService

# Delete image
deleted = await StorageService.delete_image(
    filename="550e8400-e29b-41d4-a716-446655440000.jpg",
    user_id="user-123"
)

# Delete thumbnail
deleted = await StorageService.delete_image(
    filename="123e4567-e89b-12d3-a456-426614174000.jpg",
    user_id="user-123",
    bucket_name="leaf-thumbnails"  # Specify thumbnail bucket
)
```

---

## 🎨 How Thumbnail Generation Works

### **Process Flow**:

1. **Open Image**: Load image from bytes using Pillow
2. **Convert Color Mode**: 
   - RGBA → RGB (remove transparency)
   - LA → RGB (grayscale to color)
   - P (palette) → RGB
3. **Calculate Thumbnail Size**:
   - Target: 300x300
   - Maintain aspect ratio
   - Use LANCZOS resampling (high quality)
4. **Add Padding**:
   - Create white 300x300 canvas
   - Center the resized image
5. **Optimize & Save**:
   - Format: JPEG
   - Quality: 85
   - Optimize: True
6. **Upload**: Upload to `leaf-thumbnails` bucket

### **Example Transformations**:

```
Original: 1920x1080 (16:9)
  ↓ Resize maintaining ratio
Resized: 300x169
  ↓ Add padding
Final: 300x300 (centered with white bars top/bottom)

Original: 600x800 (portrait)
  ↓ Resize maintaining ratio
Resized: 225x300
  ↓ Add padding
Final: 300x300 (centered with white bars left/right)

Original: 300x300 (square)
  ↓ No resize needed
Final: 300x300 (perfect fit)
```

---

## 🔧 Configuration Options

### **Storage Settings** (in `config.py`):

```python
class Settings(BaseSettings):
    # Storage Configuration
    STORAGE_BUCKET_SCANS: str = "leaf-scans"
    STORAGE_BUCKET_THUMBNAILS: str = "leaf-thumbnails"
    
    # File Upload Configuration
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png"]
```

### **Storage Service Constants**:

```python
class StorageService:
    # Supported formats
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
    
    # Thumbnail settings
    THUMBNAIL_SIZE = (300, 300)
    THUMBNAIL_QUALITY = 85
    
    # Retry settings
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # seconds
```

**To customize**:
- Change `THUMBNAIL_SIZE` for different dimensions
- Adjust `THUMBNAIL_QUALITY` (1-100, higher = better quality)
- Modify `MAX_RETRIES` for more/fewer retry attempts

---

## 🐛 Common Issues & Solutions

### **Issue: "Failed to upload image: 404 Not Found"**
**Cause**: Storage bucket doesn't exist
**Solution**:
1. Go to Supabase Dashboard → Storage
2. Create buckets: `leaf-scans` and `leaf-thumbnails`
3. Set both to **public**

### **Issue: "Failed to upload image: 403 Forbidden"**
**Cause**: Bucket policies too restrictive
**Solution**:
1. Go to Storage → Policies
2. Enable public read access (SELECT)
3. For testing, make bucket fully public

### **Issue: "Invalid file format '.txt'"**
**Cause**: Trying to upload non-image file
**Solution**:
- Only upload: .jpg, .jpeg, .png, .webp
- Check file extension before upload

### **Issue: "Image URL not accessible"**
**Cause**: Bucket not set to public
**Solution**:
1. Go to Storage → Click bucket name
2. Click "Settings" (gear icon)
3. Set "Public bucket" to **ON**

### **Issue: "ModuleNotFoundError: No module named 'PIL'"**
**Cause**: Pillow not installed
**Solution**:
```powershell
pip install pillow
```

### **Issue: "Upload fails after 3 retries"**
**Cause**: Network issues or Supabase down
**Solution**:
- Check internet connection
- Check Supabase status: https://status.supabase.com
- Verify SUPABASE_URL and SUPABASE_KEY in .env

---

## 📊 File Organization Structure

Files are organized by user_id:

```
Supabase Storage
├── leaf-scans/
│   ├── user-123/
│   │   ├── 550e8400-e29b-41d4-a716-446655440000.jpg
│   │   ├── abc12345-6789-4def-9012-3456789abcde.jpg
│   │   └── def45678-90ab-4cde-f012-34567890abcd.png
│   └── user-456/
│       └── 123e4567-e89b-12d3-a456-426614174000.jpg
└── leaf-thumbnails/
    ├── user-123/
    │   ├── 550e8400-e29b-41d4-a716-446655440000.jpg
    │   └── abc12345-6789-4def-9012-3456789abcde.jpg
    └── user-456/
        └── 123e4567-e89b-12d3-a456-426614174000.jpg
```

**Benefits**:
- ✅ Easy to find user's files
- ✅ Clean separation between users
- ✅ Bulk delete by user_id
- ✅ Storage analytics per user

---

## 🎯 What Can You Do Now?

### **✅ Available Features:**
- ✅ Upload images to Supabase Storage
- ✅ Generate unique filenames (UUID-based)
- ✅ Automatic thumbnail generation (300x300)
- ✅ Get public URLs for images
- ✅ Delete images from storage
- ✅ File format validation
- ✅ Image metadata extraction
- ✅ Retry logic for failed uploads
- ✅ User-based file organization

### **🔜 Next Phase: ML Integration (Phase 8)**
Phase 8 will add:
- Load TensorFlow/Keras model
- Image preprocessing
- Nutrient deficiency prediction
- Confidence scores
- Integration with Scan API

---

## 📚 Quick Reference

### **Key Methods**:

| Method | Description | Returns |
|--------|-------------|---------|
| `upload_image()` | Upload single image | (filename, url) |
| `generate_thumbnail()` | Generate & upload thumbnail | (filename, url) |
| `upload_scan_image()` | Upload image + thumbnail | dict with all URLs |
| `delete_image()` | Delete from storage | bool |
| `get_image_info()` | Get image metadata | dict with dimensions/size |

### **File Formats**:

| Format | Supported | Notes |
|--------|-----------|-------|
| `.jpg` | ✓ | Recommended |
| `.jpeg` | ✓ | Same as .jpg |
| `.png` | ✓ | Larger file size |
| `.webp` | ✓ | Modern format |
| `.gif` | ✗ | Not supported |
| `.bmp` | ✗ | Not supported |

### **Bucket Configuration**:

| Bucket | Purpose | Public | Max Size |
|--------|---------|--------|----------|
| `leaf-scans` | Original images | Yes | 10MB per file |
| `leaf-thumbnails` | Thumbnails | Yes | ~50KB per file |

---

## ✨ Summary

**Phase 7.1, 7.2 & 7.3 COMPLETE!** ✅

**Files Created**:
- ✅ services/storage_service.py - Complete storage service
- ✅ test_storage.py - Test script with verification

**Features Implemented**:
- ✅ Supabase Storage integration
- ✅ Image upload with retry logic
- ✅ Thumbnail generation (300x300, JPEG optimized)
- ✅ Public URL retrieval
- ✅ File validation and error handling
- ✅ User-based file organization
- ✅ Image deletion
- ✅ Metadata extraction

**Setup Required**:
1. ✅ Create buckets in Supabase Dashboard
2. ✅ Set buckets to public
3. ✅ Configure .env with Supabase credentials
4. ✅ Run test script to verify

**Ready for Phase 8: ML Integration!** 🚀

Want to test storage now, or proceed with Phase 8 (Machine Learning model integration)?
