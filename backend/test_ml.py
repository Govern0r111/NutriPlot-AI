"""
Test ML Engine

This script tests the Machine Learning engine including:
- Model loading
- Image preprocessing
- Nutrient deficiency prediction
- Confidence scoring

Run this to verify your ML integration.
"""

import sys
from pathlib import Path
import io

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from services.ml_engine import MLEngine, get_ml_engine, DEFICIENCY_CLASSES
from PIL import Image
import numpy as np
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def create_test_image() -> bytes:
    """Create a simple test image (green leaf-like)"""
    # Create a green image simulating a leaf
    img = Image.new('RGB', (800, 600), color=(34, 139, 34))
    
    # Add some variation
    pixels = img.load()
    for i in range(img.size[0]):
        for j in range(img.size[1]):
            # Add some random variation to make it more realistic
            variation = hash((i, j)) % 30 - 15
            pixels[i, j] = (
                max(0, min(255, 34 + variation)),
                max(0, min(255, 139 + variation)),
                max(0, min(255, 34 + variation))
            )
    
    # Save to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG', quality=90)
    img_bytes.seek(0)
    
    return img_bytes.getvalue()


def test_ml_engine():
    """Test ML engine functionality"""
    
    print("=" * 60)
    print("🧪 Testing ML Engine Integration")
    print("=" * 60)
    
    # Check TensorFlow availability
    print("\n📋 Checking Dependencies:")
    try:
        import tensorflow as tf
        print(f"  ✅ TensorFlow installed: {tf.__version__}")
    except ImportError:
        print("  ❌ TensorFlow NOT installed!")
        print("\nTo install TensorFlow:")
        print("  pip install tensorflow")
        print("\nFor GPU support (optional):")
        print("  pip install tensorflow-gpu")
        return
    
    # Initialize ML engine
    print("\n🤖 Initializing ML Engine...")
    engine = get_ml_engine()
    
    print(f"  - Model path: {engine.model_path}")
    print(f"  - Input size: {engine.INPUT_SIZE}")
    print(f"  - Confidence threshold: {engine.CONFIDENCE_THRESHOLD}")
    print(f"  - Classes: {len(DEFICIENCY_CLASSES)}")
    
    # Display classes
    print("\n📊 Deficiency Classes:")
    for i, cls in enumerate(DEFICIENCY_CLASSES):
        print(f"  {i}: {cls}")
    
    # Load model
    print("\n📦 Loading Model...")
    success = engine.load_model()
    
    if not success:
        print("  ❌ Model loading failed!")
        print("\nNote: This is expected if you don't have a trained model yet.")
        print("      A placeholder model will be created for testing.")
        print("      Predictions will be random until you train a proper model.")
    
    # Get model info
    print("\n📈 Model Information:")
    model_info = engine.get_model_info()
    for key, value in model_info.items():
        if key != 'classes':  # Skip classes (already shown)
            print(f"  - {key}: {value}")
    
    # Test image preprocessing
    print("\n🎨 Testing Image Preprocessing...")
    test_image_data = create_test_image()
    print(f"  - Created test image: {len(test_image_data)} bytes")
    
    try:
        preprocessed = engine.preprocess_image(test_image_data)
        print(f"  ✅ Preprocessing successful!")
        print(f"  - Output shape: {preprocessed.shape}")
        print(f"  - Data type: {preprocessed.dtype}")
        print(f"  - Value range: [{preprocessed.min():.2f}, {preprocessed.max():.2f}]")
        print(f"  - Mean: {preprocessed.mean():.2f}")
        print(f"  - Std: {preprocessed.std():.2f}")
    except Exception as e:
        print(f"  ❌ Preprocessing failed: {e}")
        return
    
    # Test prediction
    print("\n🔮 Testing Prediction...")
    try:
        result = engine.predict(test_image_data)
        
        print(f"  ✅ Prediction successful!")
        print(f"\n  📊 Results:")
        print(f"  - Predicted class: {result['deficiency']}")
        print(f"  - Confidence: {result['confidence']:.2%}")
        print(f"  - Is conclusive: {result['is_conclusive']}")
        print(f"  - Processing time: {result['processing_time_ms']}ms")
        print(f"    • Preprocessing: {result['preprocess_time_ms']}ms")
        print(f"    • Inference: {result['inference_time_ms']}ms")
        
        print(f"\n  📈 All Class Probabilities:")
        sorted_preds = sorted(
            result['all_predictions'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        for cls, prob in sorted_preds:
            bar = "█" * int(prob * 50)
            print(f"    {cls:30s} {prob:6.2%} {bar}")
        
        # Warning for low confidence
        if not result['is_conclusive']:
            print(f"\n  ⚠️  Warning: Low confidence prediction!")
            print(f"     Confidence {result['confidence']:.2%} is below threshold "
                  f"{engine.CONFIDENCE_THRESHOLD:.0%}")
            print(f"     Consider manual review or additional scans.")
        
    except Exception as e:
        print(f"  ❌ Prediction failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Test with different image formats
    print("\n🖼️  Testing Different Image Formats...")
    
    # RGBA image
    print("  - Testing RGBA image...")
    rgba_img = Image.new('RGBA', (600, 400), color=(100, 150, 100, 255))
    rgba_bytes = io.BytesIO()
    rgba_img.save(rgba_bytes, format='PNG')
    rgba_bytes.seek(0)
    
    try:
        preprocessed = engine.preprocess_image(rgba_bytes.getvalue())
        print(f"    ✅ RGBA → RGB conversion successful")
    except Exception as e:
        print(f"    ❌ Failed: {e}")
    
    # Grayscale image
    print("  - Testing grayscale image...")
    gray_img = Image.new('L', (600, 400), color=128)
    gray_bytes = io.BytesIO()
    gray_img.save(gray_bytes, format='JPEG')
    gray_bytes.seek(0)
    
    try:
        preprocessed = engine.preprocess_image(gray_bytes.getvalue())
        print(f"    ✅ Grayscale → RGB conversion successful")
    except Exception as e:
        print(f"    ❌ Failed: {e}")
    
    # Test multiple predictions for speed
    print("\n⚡ Performance Test (5 predictions)...")
    times = []
    for i in range(5):
        result = engine.predict(test_image_data)
        times.append(result['processing_time_ms'])
    
    print(f"  - Average time: {np.mean(times):.0f}ms")
    print(f"  - Min time: {np.min(times):.0f}ms")
    print(f"  - Max time: {np.max(times):.0f}ms")
    print(f"  - Std dev: {np.std(times):.0f}ms")
    
    print("\n" + "=" * 60)
    print("✅ All ML Engine tests completed!")
    print("=" * 60)
    
    print("\n📝 Next steps:")
    if not Path(engine.model_path).exists():
        print("  1. Train your nutrient deficiency detection model")
        print("  2. Save trained model to: backend/models/nutriplot_model.h5")
        print("  3. Update DEFICIENCY_CLASSES in ml_engine.py to match your model")
        print("  4. Re-run this test to verify trained model")
    else:
        print("  1. Integrate ML engine with Scan API endpoints")
        print("  2. Test with real leaf images")
        print("  3. Monitor prediction accuracy and confidence scores")
        print("  4. Adjust CONFIDENCE_THRESHOLD if needed")
    
    print("\n💡 Tips:")
    print("  - Low confidence predictions (< 70%) should be flagged for review")
    print("  - Consider ensemble methods for better accuracy")
    print("  - Log predictions for continuous model improvement")
    print("  - Update model periodically with new training data")


if __name__ == "__main__":
    test_ml_engine()
