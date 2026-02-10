"""
Test Storage Service

This script tests the Supabase Storage integration including:
- Image upload
- Thumbnail generation
- Public URL retrieval
- Error handling

Run this to verify your storage configuration.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from services.storage_service import StorageService
from config import settings
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def create_test_image() -> bytes:
    """Create a simple test image"""
    from PIL import Image
    import io
    
    # Create a simple colored image
    img = Image.new('RGB', (800, 600), color=(73, 109, 137))
    
    # Save to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG', quality=90)
    img_bytes.seek(0)
    
    return img_bytes.getvalue()


async def test_storage_service():
    """Test storage service functionality"""
    
    print("=" * 60)
    print("🧪 Testing Supabase Storage Integration")
    print("=" * 60)
    
    # Check configuration
    print("\n📋 Configuration Check:")
    print(f"  - Supabase URL: {settings.SUPABASE_URL[:30]}..." if settings.SUPABASE_URL else "  - Supabase URL: NOT SET ❌")
    print(f"  - Supabase Key: {'✓ SET' if settings.SUPABASE_KEY else '✗ NOT SET ❌'}")
    print(f"  - Scans Bucket: {settings.STORAGE_BUCKET_SCANS}")
    print(f"  - Thumbnails Bucket: {settings.STORAGE_BUCKET_THUMBNAILS}")
    
    if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
        print("\n❌ ERROR: Supabase credentials not configured in .env file")
        print("\nPlease set:")
        print("  SUPABASE_URL=https://your-project.supabase.co")
        print("  SUPABASE_KEY=your-anon-key")
        return
    
    # Create test image
    print("\n🎨 Creating test image...")
    test_image_data = create_test_image()
    print(f"  - Created test image: {len(test_image_data)} bytes")
    
    # Get image info
    print("\n📊 Image Information:")
    info = StorageService.get_image_info(test_image_data)
    for key, value in info.items():
        print(f"  - {key}: {value}")
    
    # Test file validation
    print("\n✅ Testing file validation...")
    try:
        StorageService._validate_image("test.jpg")
        print("  - Valid image format: test.jpg ✓")
    except ValueError as e:
        print(f"  - Error: {e} ❌")
    
    try:
        StorageService._validate_image("test.txt")
        print("  - Invalid format should fail ❌")
    except ValueError as e:
        print(f"  - Correctly rejected invalid format: {e} ✓")
    
    # Test filename generation
    print("\n🔤 Testing filename generation...")
    unique_name = StorageService._generate_unique_filename("test_image.jpg")
    print(f"  - Generated: {unique_name}")
    
    # Test upload (requires Supabase connection)
    print("\n📤 Testing image upload...")
    test_user_id = "test-user-123"
    
    try:
        filename, url = await StorageService.upload_image(
            file_data=test_image_data,
            filename="test_scan.jpg",
            user_id=test_user_id
        )
        
        print(f"  ✅ Upload successful!")
        print(f"  - Filename: {filename}")
        print(f"  - URL: {url}")
        
        # Test thumbnail generation
        print("\n🖼️  Testing thumbnail generation...")
        thumb_filename, thumb_url = await StorageService.generate_thumbnail(
            file_data=test_image_data,
            filename="test_scan.jpg",
            user_id=test_user_id
        )
        
        print(f"  ✅ Thumbnail generated!")
        print(f"  - Filename: {thumb_filename}")
        print(f"  - URL: {thumb_url}")
        
        # Test complete scan upload
        print("\n📸 Testing complete scan upload...")
        result = await StorageService.upload_scan_image(
            file_data=test_image_data,
            filename="complete_test.jpg",
            user_id=test_user_id
        )
        
        print(f"  ✅ Complete upload successful!")
        print(f"  - Image: {result['image_filename']}")
        print(f"  - Image URL: {result['image_url']}")
        print(f"  - Thumbnail: {result['thumbnail_filename']}")
        print(f"  - Thumbnail URL: {result['thumbnail_url']}")
        
        # Test deletion (cleanup)
        print("\n🗑️  Testing file deletion...")
        deleted = await StorageService.delete_image(
            filename=filename,
            user_id=test_user_id
        )
        
        if deleted:
            print(f"  ✅ File deleted successfully")
        
        # Delete thumbnail
        await StorageService.delete_image(
            filename=thumb_filename,
            user_id=test_user_id,
            bucket_name=settings.STORAGE_BUCKET_THUMBNAILS
        )
        
        # Delete complete test files
        await StorageService.delete_image(
            filename=result['image_filename'],
            user_id=test_user_id
        )
        await StorageService.delete_image(
            filename=result['thumbnail_filename'],
            user_id=test_user_id,
            bucket_name=settings.STORAGE_BUCKET_THUMBNAILS
        )
        
    except Exception as e:
        print(f"\n❌ Storage test failed: {str(e)}")
        print("\nPossible issues:")
        print("  1. Supabase credentials incorrect")
        print("  2. Storage buckets not created in Supabase Dashboard")
        print("  3. Network connectivity issues")
        print("\nTo fix:")
        print("  1. Check .env file has correct SUPABASE_URL and SUPABASE_KEY")
        print("  2. Create buckets in Supabase Dashboard:")
        print(f"     - {settings.STORAGE_BUCKET_SCANS} (public)")
        print(f"     - {settings.STORAGE_BUCKET_THUMBNAILS} (public)")
        print("  3. Ensure buckets are set to 'public' in Supabase Dashboard")
        return
    
    print("\n" + "=" * 60)
    print("✅ All storage tests passed!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("  1. Check your Supabase Dashboard to see uploaded files")
    print("  2. Verify bucket permissions are set correctly")
    print("  3. Test with real scan images in your application")


if __name__ == "__main__":
    asyncio.run(test_storage_service())
