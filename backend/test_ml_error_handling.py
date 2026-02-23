"""
Phase 16: ML Error Handling and Monitoring Tests

Tests all error scenarios and monitoring features added in Phase 16.
"""

import sys
import io
from PIL import Image
import numpy as np

# Test results tracking
test_results = []


def test_corrupted_image():
    """Test handling of corrupted/invalid image files"""
    print("\n=== Testing Corrupted Image Handling ===")
    
    from services.ml_engine import get_ml_engine, CorruptedImageError
    engine = get_ml_engine()
    
    tests = [
        ("Empty bytes", b""),
        ("Invalid data", b"This is not an image file"),
        ("Truncated JPEG", b"\xff\xd8\xff\xe0\x00\x10JFIF"),  # Incomplete JPEG header
    ]
    
    passed = 0
    for test_name, image_data in tests:
        try:
            engine.preprocess_image(image_data)
            print(f"✗ FAIL - {test_name}: Should have raised CorruptedImageError")
        except CorruptedImageError as e:
            print(f"✓ PASS - {test_name}: {str(e)[:60]}...")
            passed += 1
        except Exception as e:
            print(f"✗ FAIL - {test_name}: Wrong exception type: {type(e).__name__}")
    
    test_results.append(("Corrupted Image Handling", passed, len(tests)))
    return passed == len(tests)


def test_invalid_dimensions():
    """Test handling of images with invalid dimensions"""
    print("\n=== Testing Invalid Image Dimensions ===")
    
    from services.ml_engine import get_ml_engine, InvalidImageDimensionsError
    engine = get_ml_engine()
    
    test_cases = [
        ("Too small (10x10)", 10, 10),
        ("Too small (30x30)", 30, 30),
        # Note: Too large would require too much memory to create in test
    ]
    
    passed = 0
    for test_name, width, height in test_cases:
        # Create tiny image
        img = Image.new('RGB', (width, height), color='red')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        try:
            engine.preprocess_image(img_bytes.read())
            print(f"✗ FAIL - {test_name}: Should have raised InvalidImageDimensionsError")
        except InvalidImageDimensionsError as e:
            print(f"✓ PASS - {test_name}: {str(e)[:60]}...")
            passed += 1
        except Exception as e:
            print(f"✗ FAIL - {test_name}: Wrong exception type: {type(e).__name__}")
    
    test_results.append(("Invalid Dimensions", passed, len(test_cases)))
    return passed == len(test_cases)


def test_valid_image_preprocessing():
    """Test that valid images preprocess successfully"""
    print("\n=== Testing Valid Image Preprocessing ===")
    
    from services.ml_engine import get_ml_engine
    engine = get_ml_engine()
    
    # Create valid test images
    test_cases = [
        ("RGB image 800x600", 'RGB', 800, 600),
        ("RGBA image 1024x768", 'RGBA', 1024, 768),
        ("Large RGB image 2000x1500", 'RGB', 2000, 1500),
    ]
    
    passed = 0
    for test_name, mode, width, height in test_cases:
        # Create test image
        img = Image.new(mode, (width, height), color='green')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        try:
            preprocessed = engine.preprocess_image(img_bytes.read())
            
            # Verify output shape
            if preprocessed.shape == (1, 224, 224, 3):
                print(f"✓ PASS - {test_name}: Preprocessed to {preprocessed.shape}")
                passed += 1
            else:
                print(f"✗ FAIL - {test_name}: Wrong shape {preprocessed.shape}")
        except Exception as e:
            print(f"✗ FAIL - {test_name}: {type(e).__name__}: {str(e)[:60]}")
    
    test_results.append(("Valid Image Preprocessing", passed, len(test_cases)))
    return passed == len(test_cases)


def test_model_not_loaded_error():
    """Test handling when model isn't loaded"""
    print("\n=== Testing Model Not Loaded Error ===")
    
    from services.ml_engine import MLEngine, ModelNotLoadedError
    
    # Create engine without loading model
    engine = MLEngine()
    
    # Create test image
    img = Image.new('RGB', (800, 600), color='blue')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    try:
        engine.predict(img_bytes.read())
        print("✗ FAIL: Should have raised ModelNotLoadedError")
        test_results.append(("Model Not Loaded Error", 0, 1))
        return False
    except ModelNotLoadedError as e:
        print(f"✓ PASS: {str(e)[:60]}...")
        test_results.append(("Model Not Loaded Error", 1, 1))
        return True
    except Exception as e:
        print(f"✗ FAIL: Wrong exception type: {type(e).__name__}")
        test_results.append(("Model Not Loaded Error", 0, 1))
        return False


def test_successful_prediction():
    """Test successful prediction with valid image"""
    print("\n=== Testing Successful Prediction ===")
    
    from services.ml_engine import get_ml_engine
    engine = get_ml_engine()
    
    # Load model if not already loaded
    if not engine.model_loaded:
        success = engine.load_model()
        if not success:
            print("✗ FAIL: Could not load model")
            test_results.append(("Successful Prediction", 0, 1))
            return False
    
    # Create test image
    img = Image.new('RGB', (800, 600), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    try:
        result = engine.predict(img_bytes.read())
        
        # Verify result structure
        required_keys = [
            'deficiency', 'confidence', 'all_predictions',
            'is_conclusive', 'processing_time_ms', 'model_version',
            'prediction_id'
        ]
        
        missing_keys = [key for key in required_keys if key not in result]
        
        if missing_keys:
            print(f"✗ FAIL: Missing keys: {missing_keys}")
            test_results.append(("Successful Prediction", 0, 1))
            return False
        
        print(f"✓ PASS: Prediction successful")
        print(f"   - Deficiency: {result['deficiency']}")
        print(f"   - Confidence: {result['confidence']:.2%}")
        print(f"   - Processing time: {result['processing_time_ms']}ms")
        print(f"   - Model version: {result['model_version']}")
        print(f"   - Prediction ID: {result['prediction_id']}")
        
        test_results.append(("Successful Prediction", 1, 1))
        return True
        
    except Exception as e:
        print(f"✗ FAIL: {type(e).__name__}: {str(e)}")
        test_results.append(("Successful Prediction", 0, 1))
        return False


def test_monitoring_statistics():
    """Test that monitoring statistics are tracked"""
    print("\n=== Testing Monitoring Statistics ===")
    
    from services.ml_engine import get_ml_engine
    engine = get_ml_engine()
    
    # Get initial stats
    initial_count = engine.prediction_count
    
    # Make a prediction
    img = Image.new('RGB', (800, 600), color='yellow')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    try:
        engine.predict(img_bytes.read())
        
        # Check stats were updated
        if engine.prediction_count == initial_count + 1:
            print(f"✓ PASS: Prediction count incremented ({engine.prediction_count})")
            
            # Get model info and check statistics
            info = engine.get_model_info()
            stats = info.get('statistics', {})
            
            print(f"   - Total predictions: {stats.get('total_predictions')}")
            print(f"   - Avg inference time: {stats.get('avg_inference_time_ms')}ms")
            
            test_results.append(("Monitoring Statistics", 1, 1))
            return True
        else:
            print(f"✗ FAIL: Prediction count not updated")
            test_results.append(("Monitoring Statistics", 0, 1))
            return False
            
    except Exception as e:
        print(f"✗ FAIL: {type(e).__name__}: {str(e)}")
        test_results.append(("Monitoring Statistics", 0, 1))
        return False


def test_health_status():
    """Test ML engine health status check"""
    print("\n=== Testing Health Status ===")
    
    from services.ml_engine import get_ml_engine
    engine = get_ml_engine()
    
    try:
        health = engine.get_health_status()
        
        required_keys = ['healthy', 'model_loaded', 'tensorflow_available', 'issues']
        missing_keys = [key for key in required_keys if key not in health]
        
        if missing_keys:
            print(f"✗ FAIL: Missing keys: {missing_keys}")
            test_results.append(("Health Status", 0, 1))
            return False
        
        print(f"✓ PASS: Health status check working")
        print(f"   - Healthy: {health['healthy']}")
        print(f"   - Model loaded: {health['model_loaded']}")
        print(f"   - TensorFlow available: {health['tensorflow_available']}")
        print(f"   - Issues: {health['issues'] or 'None'}")
        
        test_results.append(("Health Status", 1, 1))
        return True
        
    except Exception as e:
        print(f"✗ FAIL: {type(e).__name__}: {str(e)}")
        test_results.append(("Health Status", 0, 1))
        return False


def test_model_checksum():
    """Test model checksum calculation"""
    print("\n=== Testing Model Checksum ===")
    
    from services.ml_engine import get_ml_engine
    engine = get_ml_engine()
    
    if engine.model_loaded and engine.model_checksum:
        print(f"✓ PASS: Model checksum calculated")
        print(f"   - Checksum: {engine.model_checksum}")
        test_results.append(("Model Checksum", 1, 1))
        return True
    elif not engine.model_loaded:
        print("⚠️  SKIP: Model not loaded (placeholder model)")
        test_results.append(("Model Checksum", 0, 0))
        return True
    else:
        print("✗ FAIL: Checksum not calculated")
        test_results.append(("Model Checksum", 0, 1))
        return False


def print_summary():
    """Print test summary"""
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    total_passed = 0
    total_tests = 0
    
    for test_name, passed, total in test_results:
        if total > 0:
            status = "✓ PASS" if passed == total else "✗ FAIL"
            percentage = (passed / total * 100) if total > 0 else 0
            print(f"{status:8s} - {test_name:30s} ({passed}/{total}, {percentage:.0f}%)")
            total_passed += passed
            total_tests += total
        else:
            print(f"⚠️ SKIP    - {test_name:30s} (not applicable)")
    
    print("=" * 60)
    print(f"Total: {total_passed}/{total_tests} tests passed ({total_passed/total_tests*100:.0f}%)")
    
    if total_passed == total_tests:
        print("\n🎉 All tests passed! Phase 16 error handling working correctly.")
        return 0
    else:
        print(f"\n⚠️  {total_tests - total_passed} test(s) failed.")
        return 1


def main():
    """Run all tests"""
    print("=" * 60)
    print("Phase 16: ML Error Handling and Monitoring Test Suite")
    print("=" * 60)
    
    # Run tests
    test_corrupted_image()
    test_invalid_dimensions()
    test_valid_image_preprocessing()
    test_model_not_loaded_error()
    test_successful_prediction()
    test_monitoring_statistics()
    test_health_status()
    test_model_checksum()
    
    # Print summary
    return print_summary()


if __name__ == "__main__":
    sys.exit(main())
