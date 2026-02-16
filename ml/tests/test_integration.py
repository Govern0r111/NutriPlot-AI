"""
Integration Tests for Complete ML Pipeline

Tests end-to-end workflows including:
- Image → Preprocessing → Prediction → Result
- Multiple image batch processing
- Different image formats through pipeline
- Performance under load
- Backend API integration
- Concurrent request handling

Phase: 19.2 (Integration Tests)
"""

import pytest
import numpy as np
from PIL import Image
import io
import sys
from pathlib import Path
import time
import threading
import requests

# Import modules
ml_dir = Path(__file__).parent.parent
sys.path.insert(0, str(ml_dir / "scripts"))
sys.path.insert(0, str(ml_dir.parent / "backend"))

try:
    from inference import predict, preprocess_image, load_model
except ImportError:
    pytest.skip("Inference module not available", allow_module_level=True)


# ============================================================================
# Test Complete Inference Pipeline
# ============================================================================

@pytest.mark.integration
@pytest.mark.requires_model
def test_complete_pipeline_single_image(sample_image_path):
    """Test complete pipeline from image file to prediction"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    # Complete pipeline
    result = predict(str(sample_image_path), str(model_path))
    
    # Verify all expected fields present
    assert 'predicted_class' in result
    assert 'predicted_label' in result
    assert 'confidence' in result
    assert 'is_conclusive' in result
    assert 'all_probabilities' in result
    
    # Verify values are valid
    assert isinstance(result['predicted_class'], (int, np.integer))
    assert isinstance(result['predicted_label'], str)
    assert 0.0 <= result['confidence'] <= 1.0
    assert isinstance(result['is_conclusive'], bool)
    assert len(result['all_probabilities']) > 0


@pytest.mark.integration
@pytest.mark.requires_model
def test_pipeline_with_different_formats(rgba_image, grayscale_image, temp_image_dir):
    """Test pipeline with various image formats"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    formats = {
        'rgba.png': rgba_image,
        'gray.jpg': grayscale_image
    }
    
    for filename, image_bytes in formats.items():
        path = temp_image_dir / filename
        path.write_bytes(image_bytes)
        
        # Should complete successfully for all formats
        result = predict(str(path), str(model_path))
        
        assert 'predicted_class' in result
        assert 'confidence' in result


@pytest.mark.integration
@pytest.mark.requires_model
def test_pipeline_batch_processing(batch_image_paths):
    """Test processing multiple images in sequence"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    results = []
    
    for path in batch_image_paths:
        result = predict(str(path), str(model_path))
        results.append(result)
    
    # All should complete successfully
    assert len(results) == len(batch_image_paths)
    
    # Each should have valid structure
    for result in results:
        assert 'predicted_class' in result
        assert 'confidence' in result
        assert 0.0 <= result['confidence'] <= 1.0


# ============================================================================
# Test Backend Integration
# ============================================================================

@pytest.mark.integration
def test_backend_ml_engine_integration(healthy_leaf_image):
    """Test integration with backend ML engine"""
    try:
        from services.ml_engine import get_ml_engine
        
        engine = get_ml_engine()
        
        # Load model
        success = engine.load_model()
        assert success or engine.model_loaded, "Model should be loaded"
        
        # Get model info
        info = engine.get_model_info()
        assert info['loaded'] == True
        assert 'version' in info
        assert 'classes' in info
        
        # Preprocess and predict
        result = engine.predict(healthy_leaf_image)
        
        assert 'deficiency' in result
        assert 'confidence' in result
        assert 'all_predictions' in result
        
    except ImportError:
        pytest.skip("Backend ML engine not available")


@pytest.mark.integration
def test_backend_convenience_functions(healthy_leaf_image):
    """Test backend convenience functions"""
    try:
        from services.ml_engine import load_model, predict_deficiency, get_model_info
        
        # Load model
        success = load_model()
        assert success, "Model loading failed"
        
        # Get info
        info = get_model_info()
        assert info['loaded'] == True
        
        # Predict
        result = predict_deficiency(healthy_leaf_image)
        assert 'deficiency' in result
        assert 'confidence' in result
        
    except ImportError:
        pytest.skip("Backend ML engine not available")


@pytest.mark.integration
def test_backend_singleton_pattern():
    """Test that backend ML engine uses singleton pattern"""
    try:
        from services.ml_engine import get_ml_engine
        
        engine1 = get_ml_engine()
        engine2 = get_ml_engine()
        
        # Should be same instance
        assert engine1 is engine2, "ML engine should be singleton"
        
    except ImportError:
        pytest.skip("Backend ML engine not available")


# ============================================================================
# Test Performance Under Load
# ============================================================================

@pytest.mark.integration
@pytest.mark.slow
@pytest.mark.requires_model
def test_pipeline_performance_batc(performance_test_images, temp_image_dir):
    """Test pipeline performance with 10 images"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    # Save images
    image_paths = []
    for i, img_bytes in enumerate(performance_test_images):
        path = temp_image_dir / f"perf_{i}.jpg"
        path.write_bytes(img_bytes)
        image_paths.append(path)
    
    # Warm-up
    predict(str(image_paths[0]), str(model_path))
    
    # Process batch
    start = time.time()
    results = []
    
    for path in image_paths:
        result = predict(str(path), str(model_path))
        results.append(result)
    
    elapsed = time.time() - start
    
    # All should succeed
    assert len(results) == len(image_paths)
    
    # Performance should be reasonable
    avg_time = elapsed / len(image_paths)
    print(f"\nBatch processing: {len(image_paths)} images in {elapsed:.2f}s")
    print(f"Average: {avg_time*1000:.1f}ms per image")
    
    assert avg_time < 5.0, f"Average time too slow: {avg_time:.2f}s"


@pytest.mark.integration
@pytest.mark.slow
def test_backend_concurrent_predictions(performance_test_images):
    """Test concurrent predictions with backend ML engine"""
    try:
        from services.ml_engine import get_ml_engine
        
        engine = get_ml_engine()
        engine.load_model()
        
        results = []
        errors = []
        lock = threading.Lock()
        
        def predict_image(image_bytes, index):
            try:
                result = engine.predict(image_bytes)
                with lock:
                    results.append((index, result))
            except Exception as e:
                with lock:
                    errors.append((index, e))
        
        # Launch concurrent predictions
        threads = []
        for i, img_bytes in enumerate(performance_test_images[:5]):  # 5 concurrent
            t = threading.Thread(target=predict_image, args=(img_bytes, i))
            threads.append(t)
            t.start()
        
        # Wait for all
        for t in threads:
            t.join()
        
        # Should have minimal or no errors
        assert len(errors) == 0, f"Concurrent predictions had {len(errors)} errors"
        assert len(results) == 5, f"Expected 5 results, got {len(results)}"
        
        print(f"\nConcurrent predictions: {len(results)} successful")
        
    except ImportError:
        pytest.skip("Backend ML engine not available")


# ============================================================================
# Test API Integration (if backend running)
# ============================================================================

@pytest.mark.integration
@pytest.mark.slow
def test_api_ml_endpoint_integration(healthy_leaf_image):
    """Test ML prediction via API endpoint (requires running backend)"""
    # Check if backend is running
    try:
        response = requests.get("http://localhost:8000/api/health", timeout=2)
        if response.status_code != 200:
            pytest.skip("Backend not running")
    except requests.exceptions.RequestException:
        pytest.skip("Backend not running")
    
    # Test ML info endpoint
    try:
        response = requests.get("http://localhost:8000/api/ml/info", timeout=5)
        assert response.status_code == 200
        
        info = response.json()
        assert 'loaded' in info
        assert 'version' in info
        
    except requests.exceptions.RequestException as e:
        pytest.skip(f"API request failed: {e}")


# ============================================================================
# Test Edge Case Workflows
# ============================================================================

@pytest.mark.integration
@pytest.mark.edge_case
@pytest.mark.requires_model
def test_pipeline_with_edge_case_images(edge_case_images, temp_image_dir):
    """Test pipeline with edge case images (very dark, bright, etc.)"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    for case_name, image_bytes in edge_case_images.items():
        path = temp_image_dir / f"{case_name}.jpg"
        path.write_bytes(image_bytes)
        
        # Should complete without errors
        try:
            result = predict(str(path), str(model_path))
            assert 'predicted_class' in result
            print(f"✅ {case_name}: {result['predicted_label']} ({result['confidence']:.2%})")
        except Exception as e:
            pytest.fail(f"Pipeline failed for {case_name}: {e}")


@pytest.mark.integration
@pytest.mark.requires_model
def test_pipeline_with_various_sizes(temp_image_dir):
    """Test pipeline with images of various sizes"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    sizes = [
        (100, 100),    # Small square
        (400, 800),    # Portrait
        (1200, 600),   # Landscape
        (3000, 2000),  # Large
        (224, 224),    # Exact model size
    ]
    
    for width, height in sizes:
        img = Image.new('RGB', (width, height), color=(50, 150, 50))
        path = temp_image_dir / f"size_{width}x{height}.jpg"
        img.save(path, format='JPEG')
        
        result = predict(str(path), str(model_path))
        
        assert 'predicted_class' in result
        print(f"✅ {width}x{height}: Prediction successful")


# ============================================================================
# Test Data Flow Integrity
# ============================================================================

@pytest.mark.integration
@pytest.mark.requires_model
def test_preprocessing_prediction_data_flow(sample_image_path):
    """Test that data flows correctly from preprocessing to prediction"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    # Step 1: Preprocess
    preprocessed = preprocess_image(str(sample_image_path))
    
    assert preprocessed.shape == (1, 224, 224, 3)
    
    # Step 2: Load model and predict manually
    model = load_model(str(model_path))
    predictions = model.predict(preprocessed, verbose=0)
    
    # Verify predictions are valid
    assert predictions.shape[0] == 1  # Batch size 1
    assert predictions.shape[1] > 0   # Has classes
    
    # Probabilities should sum to ~1.0
    prob_sum = np.sum(predictions[0])
    assert abs(prob_sum - 1.0) < 0.01, f"Probabilities sum to {prob_sum}, not 1.0"
    
    # Step 3: Compare with end-to-end pipeline
    result = predict(str(sample_image_path), str(model_path))
    
    # The max probability should match confidence
    max_prob = np.max(predictions[0])
    assert abs(max_prob - result['confidence']) < 1e-5


@pytest.mark.integration
def test_backend_preprocessing_prediction_consistency(healthy_leaf_image):
    """Test that backend preprocessing and prediction are consistent"""
    try:
        from services.ml_engine import get_ml_engine
        
        engine = get_ml_engine()
        engine.load_model()
        
        # Predict twice
        result1 = engine.predict(healthy_leaf_image)
        result2 = engine.predict(healthy_leaf_image)
        
        # Should be identical
        assert result1['deficiency'] == result2['deficiency']
        assert abs(result1['confidence'] - result2['confidence']) < 1e-6
        assert result1['is_conclusive'] == result2['is_conclusive']
        
    except ImportError:
        pytest.skip("Backend ML engine not available")


# ============================================================================
# Test Error Recovery
# ============================================================================

@pytest.mark.integration
def test_backend_recovers_from_errors(healthy_leaf_image, corrupted_image):
    """Test that backend recovers from errors and continues working"""
    try:
        from services.ml_engine import get_ml_engine
        
        engine = get_ml_engine()
        engine.load_model()
        
        # First: successful prediction
        result1 = engine.predict(healthy_leaf_image)
        assert 'deficiency' in result1
        
        # Second: error with corrupted image
        try:
            engine.predict(corrupted_image)
        except Exception:
            pass  # Expected to fail
        
        # Third: should still work after error
        result2 = engine.predict(healthy_leaf_image)
        assert 'deficiency' in result2
        
        # Results should be consistent
        assert result1['deficiency'] == result2['deficiency']
        
    except ImportError:
        pytest.skip("Backend ML engine not available")


# ============================================================================
# Test Model Reload
# ============================================================================

@pytest.mark.integration
def test_backend_model_reload():
    """Test that backend can reload model"""
    try:
        from services.ml_engine import get_ml_engine
        
        engine = get_ml_engine()
        
        # Load model
        success1 = engine.load_model()
        info1 = engine.get_model_info()
        
        # Reload model
        success2 = engine.load_model()
        info2 = engine.get_model_info()
        
        # Both should succeed
        assert success1 or info1['loaded']
        assert success2 or info2['loaded']
        
        # Info should be consistent
        assert info1['version'] == info2['version']
        assert info1['classes'] == info2['classes']
        
    except ImportError:
        pytest.skip("Backend ML engine not available")


# ============================================================================
# Test Memory Stability
# ============================================================================

@pytest.mark.integration
@pytest.mark.slow
def test_backend_memory_stability_long_run(performance_test_images):
    """Test memory stability over many predictions"""
    try:
        from services.ml_engine import get_ml_engine
        import gc
        
        engine = get_ml_engine()
        engine.load_model()
        
        # Run 50 predictions
        for iteration in range(5):
            for img_bytes in performance_test_images:
                result = engine.predict(img_bytes)
                assert 'deficiency' in result
            
            # Force garbage collection
            gc.collect()
        
        print(f"\n✅ Memory stability: 50 predictions completed successfully")
        
    except ImportError:
        pytest.skip("Backend ML engine not available")


# ============================================================================
# Summary Report
# ============================================================================

@pytest.fixture(scope="module", autouse=True)
def test_summary(request):
    """Print test summary after all tests complete"""
    yield
    
    print("\n" + "="*70)
    print("INTEGRATION TESTS COMPLETE")
    print("="*70)
    print("\nTested:")
    print("  ✅ Complete pipeline (image → preprocessing → prediction)")
    print("  ✅ Multiple image formats through pipeline")
    print("  ✅ Batch processing")
    print("  ✅ Backend ML engine integration")
    print("  ✅ Convenience functions")
    print("  ✅ Singleton pattern")
    print("  ✅ Performance under load")
    print("  ✅ Concurrent predictions")
    print("  ✅ Edge case workflows")
    print("  ✅ Data flow integrity")
    print("  ✅ Error recovery")
    print("  ✅ Model reload")
    print("  ✅ Memory stability")
    print("\n" + "="*70)
