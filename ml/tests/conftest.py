"""
Pytest Configuration and Shared Fixtures for ML Tests

Provides reusable fixtures, utilities, and configuration for all ML tests.

Phase: 19 (Testing and Validation)
"""

import pytest
import numpy as np
from PIL import Image
import io
import sys
from pathlib import Path
import tempfile
import shutil

# Add parent directories to path for imports
ml_dir = Path(__file__).parent.parent
sys.path.insert(0, str(ml_dir))
sys.path.insert(0, str(ml_dir / "scripts"))


# ============================================================================
# Image Generation Fixtures
# ============================================================================

@pytest.fixture
def healthy_leaf_image():
    """Generate a healthy green leaf image (800x600 JPEG)"""
    img = Image.new('RGB', (800, 600), color=(34, 139, 34))
    
    # Add natural variation
    pixels = img.load()
    for i in range(img.size[0]):
        for j in range(img.size[1]):
            variation = (hash((i, j)) % 30) - 15
            pixels[i, j] = (
                max(0, min(255, 34 + variation)),
                max(0, min(255, 139 + variation)),
                max(0, min(255, 34 + variation))
            )
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG', quality=90)
    img_bytes.seek(0)
    return img_bytes.getvalue()


@pytest.fixture
def yellow_leaf_image():
    """Generate a yellow leaf image (nitrogen deficiency)"""
    img = Image.new('RGB', (800, 600), color=(200, 200, 50))
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG', quality=90)
    img_bytes.seek(0)
    return img_bytes.getvalue()


@pytest.fixture
def brown_leaf_image():
    """Generate a brown leaf image (potassium deficiency)"""
    img = Image.new('RGB', (800, 600), color=(139, 90, 43))
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG', quality=90)
    img_bytes.seek(0)
    return img_bytes.getvalue()


@pytest.fixture
def rgba_image():
    """Generate an RGBA PNG image"""
    img = Image.new('RGBA', (600, 400), color=(100, 150, 100, 255))
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes.getvalue()


@pytest.fixture
def grayscale_image():
    """Generate a grayscale image"""
    img = Image.new('L', (600, 400), color=128)
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes.getvalue()


@pytest.fixture
def palette_image():
    """Generate a palette mode (P) image"""
    img = Image.new('P', (600, 400))
    # Add simple palette
    img.putpalette([i for i in range(256)] * 3)
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes.getvalue()


@pytest.fixture
def tiny_image():
    """Generate a very small image (10x10)"""
    img = Image.new('RGB', (10, 10), color=(50, 150, 50))
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes.getvalue()


@pytest.fixture
def large_image():
    """Generate a very large image (5000x4000)"""
    img = Image.new('RGB', (5000, 4000), color=(50, 150, 50))
    
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG', quality=85)
    img_bytes.seek(0)
    return img_bytes.getvalue()


@pytest.fixture
def corrupted_image():
    """Generate corrupted image bytes"""
    return b'\x89PNG\r\n\x1a\n\x00\x00\x00INVALID_DATA'


@pytest.fixture
def empty_image():
    """Generate empty image bytes"""
    return b''


# ============================================================================
# Preprocessed Tensor Fixtures
# ============================================================================

@pytest.fixture
def preprocessed_tensor():
    """Generate a valid preprocessed tensor (1, 224, 224, 3)"""
    return np.random.randn(1, 224, 224, 3).astype(np.float32)


@pytest.fixture
def batch_preprocessed_tensors():
    """Generate a batch of preprocessed tensors (5, 224, 224, 3)"""
    return np.random.randn(5, 224, 224, 3).astype(np.float32)


# ============================================================================
# Model Mock Fixtures
# ============================================================================

@pytest.fixture
def mock_model_predictions():
    """Generate mock model prediction output"""
    # Simulate confidence scores for 11 classes
    predictions = np.random.rand(1, 11).astype(np.float32)
    # Normalize to sum to 1 (softmax)
    predictions = predictions / predictions.sum(axis=1, keepdims=True)
    return predictions


@pytest.fixture
def high_confidence_predictions():
    """Generate high confidence predictions (>0.7)"""
    predictions = np.zeros((1, 11), dtype=np.float32)
    predictions[0, 2] = 0.87  # Nitrogen deficiency at 87%
    predictions[0, 0] = 0.10  # Healthy at 10%
    predictions[0, 5] = 0.03  # Others low
    return predictions


@pytest.fixture
def low_confidence_predictions():
    """Generate low confidence predictions (<0.7)"""
    predictions = np.ones((1, 11), dtype=np.float32) / 11  # All equal ~9%
    predictions[0, 3] = 0.15  # Slightly higher but still low
    predictions = predictions / predictions.sum(axis=1, keepdims=True)
    return predictions


# ============================================================================
# Temporary Directory Fixtures
# ============================================================================

@pytest.fixture
def temp_model_dir():
    """Create a temporary directory for model files"""
    temp_dir = tempfile.mkdtemp()
    yield Path(temp_dir)
    shutil.rmtree(temp_dir)


@pytest.fixture
def temp_image_dir():
    """Create a temporary directory for test images"""
    temp_dir = tempfile.mkdtemp()
    yield Path(temp_dir)
    shutil.rmtree(temp_dir)


# ============================================================================
# File Path Fixtures
# ============================================================================

@pytest.fixture
def sample_image_path(temp_image_dir, healthy_leaf_image):
    """Create a sample image file and return its path"""
    image_path = temp_image_dir / "sample_leaf.jpg"
    image_path.write_bytes(healthy_leaf_image)
    return image_path


@pytest.fixture
def batch_image_paths(temp_image_dir, healthy_leaf_image, yellow_leaf_image, brown_leaf_image):
    """Create multiple sample images and return their paths"""
    paths = []
    
    # Healthy image
    path1 = temp_image_dir / "healthy_1.jpg"
    path1.write_bytes(healthy_leaf_image)
    paths.append(path1)
    
    # Yellow image
    path2 = temp_image_dir / "yellow_1.jpg"
    path2.write_bytes(yellow_leaf_image)
    paths.append(path2)
    
    # Brown image
    path3 = temp_image_dir / "brown_1.jpg"
    path3.write_bytes(brown_leaf_image)
    paths.append(path3)
    
    return paths


# ============================================================================
# Class Labels Fixtures
# ============================================================================

@pytest.fixture
def deficiency_classes():
    """Return the list of deficiency class names"""
    return [
        "Healthy",
        "Calcium Deficiency",
        "Nitrogen Deficiency",
        "Phosphorus Deficiency",
        "Potassium Deficiency",
        "Magnesium Deficiency",
        "Iron Deficiency",
        "Zinc Deficiency",
        "Sulfur Deficiency",
        "Boron Deficiency",
        "Manganese Deficiency"
    ]


# ============================================================================
# Performance Testing Fixtures
# ============================================================================

@pytest.fixture
def performance_test_images():
    """Generate 10 images for performance testing"""
    images = []
    for i in range(10):
        img = Image.new('RGB', (800, 600), color=(50 + i*10, 150, 50))
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG', quality=90)
        img_bytes.seek(0)
        images.append(img_bytes.getvalue())
    return images


# ============================================================================
# Edge Case Fixtures
# ============================================================================

@pytest.fixture
def edge_case_images():
    """Generate various edge case images"""
    cases = {}
    
    # Very dark image
    dark = Image.new('RGB', (500, 500), color=(10, 10, 10))
    dark_bytes = io.BytesIO()
    dark.save(dark_bytes, format='JPEG')
    dark_bytes.seek(0)
    cases['very_dark'] = dark_bytes.getvalue()
    
    # Very bright image
    bright = Image.new('RGB', (500, 500), color=(245, 245, 245))
    bright_bytes = io.BytesIO()
    bright.save(bright_bytes, format='JPEG')
    bright_bytes.seek(0)
    cases['very_bright'] = bright_bytes.getvalue()
    
    # High contrast image
    contrast = Image.new('RGB', (500, 500), color=(0, 0, 0))
    for i in range(250, 500):
        for j in range(500):
            contrast.putpixel((i, j), (255, 255, 255))
    contrast_bytes = io.BytesIO()
    contrast.save(contrast_bytes, format='JPEG')
    contrast_bytes.seek(0)
    cases['high_contrast'] = contrast_bytes.getvalue()
    
    # Square image
    square = Image.new('RGB', (600, 600), color=(50, 150, 50))
    square_bytes = io.BytesIO()
    square.save(square_bytes, format='JPEG')
    square_bytes.seek(0)
    cases['square'] = square_bytes.getvalue()
    
    # Portrait orientation
    portrait = Image.new('RGB', (400, 800), color=(50, 150, 50))
    portrait_bytes = io.BytesIO()
    portrait.save(portrait_bytes, format='JPEG')
    portrait_bytes.seek(0)
    cases['portrait'] = portrait_bytes.getvalue()
    
    # Landscape orientation
    landscape = Image.new('RGB', (1200, 600), color=(50, 150, 50))
    landscape_bytes = io.BytesIO()
    landscape.save(landscape_bytes, format='JPEG')
    landscape_bytes.seek(0)
    cases['landscape'] = landscape_bytes.getvalue()
    
    return cases


# ============================================================================
# Pytest Configuration
# ============================================================================

def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "unit: Unit tests for individual functions"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests for complete workflows"
    )
    config.addinivalue_line(
        "markers", "slow: Tests that take significant time to run"
    )
    config.addinivalue_line(
        "markers", "requires_model: Tests that require trained model file"
    )
    config.addinivalue_line(
        "markers", "edge_case: Edge case and boundary tests"
    )
