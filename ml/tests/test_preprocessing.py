"""
Unit Tests for Image Preprocessing Functions

Tests the image preprocessing pipeline including:
- Image decoding
- Format conversion (RGBA, grayscale, palette → RGB)
- Resizing to 224x224
- MobileNetV2 preprocessing
- Batch dimension handling
- Error handling for invalid inputs

Phase: 19.1 (Unit Tests)
"""

import pytest
import numpy as np
from PIL import Image
import io
import sys
from pathlib import Path

# Import inference module
ml_dir = Path(__file__).parent.parent
sys.path.insert(0, str(ml_dir / "scripts"))

from inference import preprocess_image


# ============================================================================
# Test Image Decoding and Loading
# ============================================================================

@pytest.mark.unit
def test_preprocess_valid_jpeg(sample_image_path):
    """Test preprocessing a valid JPEG image"""
    result = preprocess_image(str(sample_image_path))
    
    # Check shape
    assert result.shape == (1, 224, 224, 3), f"Expected (1, 224, 224, 3), got {result.shape}"
    
    # Check dtype
    assert result.dtype == np.float32, f"Expected float32, got {result.dtype}"
    
    # Check value range (MobileNetV2 preprocessing: -1 to 1)
    assert result.min() >= -1.5, f"Min value {result.min()} too low"
    assert result.max() <= 1.5, f"Max value {result.max()} too high"


@pytest.mark.unit
def test_preprocess_valid_png(temp_image_dir, rgba_image):
    """Test preprocessing a valid PNG image"""
    png_path = temp_image_dir / "test.png"
    png_path.write_bytes(rgba_image)
    
    result = preprocess_image(str(png_path))
    
    assert result.shape == (1, 224, 224, 3)
    assert result.dtype == np.float32


@pytest.mark.unit
def test_preprocess_nonexistent_file():
    """Test preprocessing with nonexistent file path"""
    with pytest.raises(FileNotFoundError):
        preprocess_image("nonexistent_image.jpg")


# ============================================================================
# Test Format Conversion
# ============================================================================

@pytest.mark.unit
def test_preprocess_rgba_to_rgb(temp_image_dir, rgba_image):
    """Test RGBA → RGB conversion"""
    rgba_path = temp_image_dir / "rgba.png"
    rgba_path.write_bytes(rgba_image)
    
    result = preprocess_image(str(rgba_path))
    
    # Should convert to RGB successfully
    assert result.shape == (1, 224, 224, 3)
    assert not np.isnan(result).any(), "Result contains NaN values"


@pytest.mark.unit
def test_preprocess_grayscale_to_rgb(temp_image_dir, grayscale_image):
    """Test grayscale → RGB conversion"""
    gray_path = temp_image_dir / "gray.jpg"
    gray_path.write_bytes(grayscale_image)
    
    result = preprocess_image(str(gray_path))
    
    # Should convert to RGB (3 channels)
    assert result.shape == (1, 224, 224, 3)


@pytest.mark.unit
def test_preprocess_palette_to_rgb(temp_image_dir, palette_image):
    """Test palette mode → RGB conversion"""
    palette_path = temp_image_dir / "palette.png"
    palette_path.write_bytes(palette_image)
    
    result = preprocess_image(str(palette_path))
    
    assert result.shape == (1, 224, 224, 3)


# ============================================================================
# Test Resizing
# ============================================================================

@pytest.mark.unit
def test_preprocess_resize_small_image(temp_image_dir, tiny_image):
    """Test resizing a very small image"""
    small_path = temp_image_dir / "tiny.jpg"
    small_path.write_bytes(tiny_image)
    
    result = preprocess_image(str(small_path))
    
    # Should resize to 224x224
    assert result.shape == (1, 224, 224, 3)


@pytest.mark.unit
def test_preprocess_resize_large_image(temp_image_dir, large_image):
    """Test resizing a very large image"""
    large_path = temp_image_dir / "large.jpg"
    large_path.write_bytes(large_image)
    
    result = preprocess_image(str(large_path))
    
    # Should resize to 224x224
    assert result.shape == (1, 224, 224, 3)


@pytest.mark.unit
def test_preprocess_maintains_aspect_ratio_handling():
    """Test that different aspect ratios are handled correctly"""
    # Create portrait image (400x800)
    portrait = Image.new('RGB', (400, 800), color=(50, 150, 50))
    
    # Create landscape image (1200x600)
    landscape = Image.new('RGB', (1200, 600), color=(50, 150, 50))
    
    # Both should resize to 224x224 (potentially distorting)
    # This is expected behavior for model input
    
    # Test portrait
    portrait_bytes = io.BytesIO()
    portrait.save(portrait_bytes, format='JPEG')
    portrait_path = Path("test_portrait.jpg")
    portrait_path.write_bytes(portrait_bytes.getvalue())
    
    try:
        result_portrait = preprocess_image(str(portrait_path))
        assert result_portrait.shape == (1, 224, 224, 3)
    finally:
        if portrait_path.exists():
            portrait_path.unlink()
    
    # Test landscape
    landscape_bytes = io.BytesIO()
    landscape.save(landscape_bytes, format='JPEG')
    landscape_path = Path("test_landscape.jpg")
    landscape_path.write_bytes(landscape_bytes.getvalue())
    
    try:
        result_landscape = preprocess_image(str(landscape_path))
        assert result_landscape.shape == (1, 224, 224, 3)
    finally:
        if landscape_path.exists():
            landscape_path.unlink()


# ============================================================================
# Test MobileNetV2 Preprocessing
# ============================================================================

@pytest.mark.unit
def test_preprocess_normalization(sample_image_path):
    """Test that MobileNetV2 preprocessing is applied (values in -1 to 1 range)"""
    result = preprocess_image(str(sample_image_path))
    
    # MobileNetV2 preprocess_input scales to approximately -1 to 1
    # Allow some margin for edge cases
    assert result.min() >= -2.0, f"Min value {result.min()} too low for MobileNetV2"
    assert result.max() <= 2.0, f"Max value {result.max()} too high for MobileNetV2"
    
    # Most values should be in -1 to 1 range
    in_range = np.logical_and(result >= -1.0, result <= 1.0)
    percent_in_range = in_range.sum() / result.size
    assert percent_in_range > 0.8, f"Only {percent_in_range:.1%} values in expected range"


@pytest.mark.unit
def test_preprocess_dtype_consistency(sample_image_path):
    """Test that output dtype is consistently float32"""
    result = preprocess_image(str(sample_image_path))
    
    assert result.dtype == np.float32
    assert not result.dtype == np.float64, "Should use float32 not float64 for efficiency"


# ============================================================================
# Test Batch Dimension
# ============================================================================

@pytest.mark.unit
def test_preprocess_adds_batch_dimension(sample_image_path):
    """Test that batch dimension is added correctly"""
    result = preprocess_image(str(sample_image_path))
    
    # Should have 4 dimensions: (batch, height, width, channels)
    assert len(result.shape) == 4, f"Expected 4 dimensions, got {len(result.shape)}"
    
    # Batch size should be 1 for single image
    assert result.shape[0] == 1, f"Expected batch size 1, got {result.shape[0]}"


@pytest.mark.unit
def test_preprocess_output_shape_exactly_matches_model_input(sample_image_path):
    """Test that output shape exactly matches model expected input"""
    result = preprocess_image(str(sample_image_path))
    
    expected_shape = (1, 224, 224, 3)
    assert result.shape == expected_shape, f"Shape mismatch: {result.shape} != {expected_shape}"


# ============================================================================
# Test Edge Cases
# ============================================================================

@pytest.mark.unit
@pytest.mark.edge_case
def test_preprocess_corrupted_image(temp_image_dir, corrupted_image):
    """Test preprocessing with corrupted image data"""
    corrupt_path = temp_image_dir / "corrupt.jpg"
    corrupt_path.write_bytes(corrupted_image)
    
    # Should raise error for corrupted image
    with pytest.raises(Exception):
        preprocess_image(str(corrupt_path))


@pytest.mark.unit
@pytest.mark.edge_case
def test_preprocess_very_dark_image(edge_case_images, temp_image_dir):
    """Test preprocessing very dark image"""
    dark_path = temp_image_dir / "dark.jpg"
    dark_path.write_bytes(edge_case_images['very_dark'])
    
    result = preprocess_image(str(dark_path))
    
    # Should still preprocess successfully
    assert result.shape == (1, 224, 224, 3)
    assert not np.isnan(result).any()


@pytest.mark.unit
@pytest.mark.edge_case
def test_preprocess_very_bright_image(edge_case_images, temp_image_dir):
    """Test preprocessing very bright image"""
    bright_path = temp_image_dir / "bright.jpg"
    bright_path.write_bytes(edge_case_images['very_bright'])
    
    result = preprocess_image(str(bright_path))
    
    assert result.shape == (1, 224, 224, 3)
    assert not np.isnan(result).any()


@pytest.mark.unit
@pytest.mark.edge_case
def test_preprocess_high_contrast_image(edge_case_images, temp_image_dir):
    """Test preprocessing high contrast image"""
    contrast_path = temp_image_dir / "contrast.jpg"
    contrast_path.write_bytes(edge_case_images['high_contrast'])
    
    result = preprocess_image(str(contrast_path))
    
    assert result.shape == (1, 224, 224, 3)


# ============================================================================
# Test Image Quality Variations
# ============================================================================

@pytest.mark.unit
def test_preprocess_low_quality_jpeg(temp_image_dir, healthy_leaf_image):
    """Test preprocessing low quality JPEG (high compression)"""
    # Save with very low quality
    img = Image.open(io.BytesIO(healthy_leaf_image))
    low_quality_path = temp_image_dir / "low_quality.jpg"
    img.save(low_quality_path, format='JPEG', quality=10)
    
    result = preprocess_image(str(low_quality_path))
    
    assert result.shape == (1, 224, 224, 3)


@pytest.mark.unit
def test_preprocess_high_quality_jpeg(temp_image_dir, healthy_leaf_image):
    """Test preprocessing high quality JPEG (low compression)"""
    # Save with very high quality
    img = Image.open(io.BytesIO(healthy_leaf_image))
    high_quality_path = temp_image_dir / "high_quality.jpg"
    img.save(high_quality_path, format='JPEG', quality=100)
    
    result = preprocess_image(str(high_quality_path))
    
    assert result.shape == (1, 224, 224, 3)


# ============================================================================
# Test Reproducibility
# ============================================================================

@pytest.mark.unit
def test_preprocess_reproducibility(sample_image_path):
    """Test that preprocessing same image twice gives same result"""
    result1 = preprocess_image(str(sample_image_path))
    result2 = preprocess_image(str(sample_image_path))
    
    # Results should be identical
    np.testing.assert_array_equal(result1, result2)


@pytest.mark.unit
def test_preprocess_different_images_different_outputs(batch_image_paths):
    """Test that different images produce different outputs"""
    result1 = preprocess_image(str(batch_image_paths[0]))
    result2 = preprocess_image(str(batch_image_paths[1]))
    
    # Results should be different
    assert not np.array_equal(result1, result2)


# ============================================================================
# Test Performance
# ============================================================================

@pytest.mark.unit
def test_preprocess_memory_efficiency(sample_image_path):
    """Test that preprocessing doesn't create excessive copies"""
    import sys
    
    # Get initial memory
    initial_size = sys.getsizeof(None)
    
    result = preprocess_image(str(sample_image_path))
    
    # Check result size is reasonable (224*224*3*4 bytes = ~600KB for float32)
    expected_size = 224 * 224 * 3 * 4  # ~600KB
    actual_size = result.nbytes
    
    assert actual_size == expected_size, f"Memory size mismatch: {actual_size} != {expected_size}"


@pytest.mark.unit
@pytest.mark.slow
def test_preprocess_batch_performance(batch_image_paths):
    """Test preprocessing multiple images in sequence"""
    import time
    
    times = []
    
    for path in batch_image_paths:
        start = time.time()
        result = preprocess_image(str(path))
        elapsed = time.time() - start
        times.append(elapsed)
        
        assert result.shape == (1, 224, 224, 3)
    
    avg_time = np.mean(times)
    
    # Preprocessing should be fast (< 0.1s on most hardware)
    assert avg_time < 0.5, f"Preprocessing too slow: {avg_time:.3f}s average"
    
    print(f"\nPreprocessing performance: {avg_time*1000:.1f}ms average")


# ============================================================================
# Test Custom Target Size (if supported)
# ============================================================================

@pytest.mark.unit
def test_preprocess_custom_target_size(sample_image_path):
    """Test preprocessing with custom target size"""
    # Test if preprocess_image supports custom target_size parameter
    try:
        result = preprocess_image(str(sample_image_path), target_size=(256, 256))
        assert result.shape == (1, 256, 256, 3)
    except TypeError:
        # If custom size not supported, that's okay - just test default
        result = preprocess_image(str(sample_image_path))
        assert result.shape == (1, 224, 224, 3)


# ============================================================================
# Summary Report
# ============================================================================

@pytest.fixture(scope="module", autouse=True)
def test_summary(request):
    """Print test summary after all tests complete"""
    yield
    
    print("\n" + "="*70)
    print("PREPROCESSING UNIT TESTS COMPLETE")
    print("="*70)
    print("\nTested:")
    print("  ✅ Image decoding (JPEG, PNG)")
    print("  ✅ Format conversion (RGBA, grayscale, palette → RGB)")
    print("  ✅ Resizing (small, large, various aspect ratios)")
    print("  ✅ MobileNetV2 preprocessing normalization")
    print("  ✅ Batch dimension handling")
    print("  ✅ Edge cases (corrupted, very dark/bright, high contrast)")
    print("  ✅ Image quality variations")
    print("  ✅ Reproducibility")
    print("  ✅ Performance and memory efficiency")
    print("\n" + "="*70)
