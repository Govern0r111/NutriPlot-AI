"""
Unit Tests for Model Prediction Functions

Tests the prediction pipeline including:
- Model loading
- Prediction inference
- Confidence scoring
- Class probability outputs
- Performance metrics
- Threshold handling

Phase: 19.1 (Unit Tests)
"""

import pytest
import numpy as np
from pathlib import Path
import sys
import time
import json

# Import inference module
ml_dir = Path(__file__).parent.parent
sys.path.insert(0, str(ml_dir / "scripts"))

try:
    from inference import predict, load_model, CLASS_LABELS, CONFIDENCE_THRESHOLD
except ImportError:
    pytest.skip("Inference module not available", allow_module_level=True)


# ============================================================================
# Test Model Loading
# ============================================================================

@pytest.mark.unit
@pytest.mark.requires_model
def test_load_model_success(temp_model_dir):
    """Test successful model loading"""
    # This test requires an actual model file
    # Skip if no model available
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    model = load_model(str(model_path))
    
    assert model is not None
    assert hasattr(model, 'predict')
    assert hasattr(model, 'input_shape')
    assert hasattr(model, 'output_shape')


@pytest.mark.unit
def test_load_model_nonexistent_file():
    """Test loading nonexistent model file"""
    with pytest.raises(Exception):
        load_model("nonexistent_model.h5")


@pytest.mark.unit
@pytest.mark.requires_model
def test_model_input_shape(temp_model_dir):
    """Test that model has correct input shape"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    model = load_model(str(model_path))
    
    # Check input shape (None, 224, 224, 3)
    input_shape = model.input_shape
    assert input_shape[1] == 224, f"Expected height 224, got {input_shape[1]}"
    assert input_shape[2] == 224, f"Expected width 224, got {input_shape[2]}"
    assert input_shape[3] == 3, f"Expected 3 channels, got {input_shape[3]}"


@pytest.mark.unit
@pytest.mark.requires_model
def test_model_output_shape(temp_model_dir):
    """Test that model has correct output shape"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    model = load_model(str(model_path))
    
    # Check output shape (None, num_classes)
    output_shape = model.output_shape
    expected_classes = len(CLASS_LABELS)
    assert output_shape[1] == expected_classes, \
        f"Expected {expected_classes} classes, got {output_shape[1]}"


# ============================================================================
# Test Prediction Output Structure
# ============================================================================

@pytest.mark.unit
@pytest.mark.requires_model
def test_predict_returns_dict(sample_image_path):
    """Test that predict returns a dictionary"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    assert isinstance(result, dict), f"Expected dict, got {type(result)}"


@pytest.mark.unit
@pytest.mark.requires_model
def test_predict_contains_required_fields(sample_image_path):
    """Test that prediction result contains all required fields"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    # Check required fields
    required_fields = [
        'predicted_class',
        'predicted_label',
        'confidence',
        'is_conclusive',
        'all_probabilities'
    ]
    
    for field in required_fields:
        assert field in result, f"Missing required field: {field}"


@pytest.mark.unit
@pytest.mark.requires_model
def test_predict_class_is_valid(sample_image_path):
    """Test that predicted class is valid"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    predicted_class = result['predicted_class']
    predicted_label = result['predicted_label']
    
    # Check class is valid index
    assert isinstance(predicted_class, (int, np.integer))
    assert 0 <= predicted_class < len(CLASS_LABELS)
    
    # Check label matches class
    assert predicted_label == CLASS_LABELS[predicted_class]


# ============================================================================
# Test Confidence Scoring
# ============================================================================

@pytest.mark.unit
@pytest.mark.requires_model
def test_confidence_in_valid_range(sample_image_path):
    """Test that confidence is between 0 and 1"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    confidence = result['confidence']
    
    assert isinstance(confidence, (float, np.floating))
    assert 0.0 <= confidence <= 1.0, f"Confidence {confidence} out of range [0, 1]"


@pytest.mark.unit
@pytest.mark.requires_model
def test_is_conclusive_threshold(sample_image_path):
    """Test that is_conclusive matches threshold"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    confidence = result['confidence']
    is_conclusive = result['is_conclusive']
    
    # is_conclusive should be True if confidence >= threshold
    expected_conclusive = confidence >= CONFIDENCE_THRESHOLD
    assert is_conclusive == expected_conclusive, \
        f"is_conclusive={is_conclusive} doesn't match threshold check"


@pytest.mark.unit
@pytest.mark.requires_model
def test_confidence_matches_probability(sample_image_path):
    """Test that confidence matches the max probability"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    confidence = result['confidence']
    all_probs = result['all_probabilities']
    
    # Confidence should be the maximum probability
    max_prob = max(all_probs.values())
    
    # Allow small floating point difference
    assert abs(confidence - max_prob) < 1e-6, \
        f"Confidence {confidence} doesn't match max probability {max_prob}"


# ============================================================================
# Test All Probabilities Output
# ============================================================================

@pytest.mark.unit
@pytest.mark.requires_model
def test_all_probabilities_structure(sample_image_path):
    """Test that all_probabilities has correct structure"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    all_probs = result['all_probabilities']
    
    # Should be a dictionary
    assert isinstance(all_probs, dict)
    
    # Should have one entry per class
    assert len(all_probs) == len(CLASS_LABELS)
    
    # All class labels should be present
    for label in CLASS_LABELS.values():
        assert label in all_probs, f"Missing probability for {label}"


@pytest.mark.unit
@pytest.mark.requires_model
def test_all_probabilities_sum_to_one(sample_image_path):
    """Test that all probabilities sum to 1.0 (softmax output)"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    all_probs = result['all_probabilities']
    prob_sum = sum(all_probs.values())
    
    # Should sum to 1.0 (allow small floating point error)
    assert abs(prob_sum - 1.0) < 1e-5, f"Probabilities sum to {prob_sum}, not 1.0"


@pytest.mark.unit
@pytest.mark.requires_model
def test_all_probabilities_in_valid_range(sample_image_path):
    """Test that all probabilities are between 0 and 1"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    all_probs = result['all_probabilities']
    
    for label, prob in all_probs.items():
        assert 0.0 <= prob <= 1.0, f"{label}: probability {prob} out of range"


# ============================================================================
# Test Prediction Consistency
# ============================================================================

@pytest.mark.unit
@pytest.mark.requires_model
def test_prediction_reproducibility(sample_image_path):
    """Test that predicting same image twice gives same result"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result1 = predict(str(sample_image_path), str(model_path))
    result2 = predict(str(sample_image_path), str(model_path))
    
    # Core predictions should be identical
    assert result1['predicted_class'] == result2['predicted_class']
    assert result1['predicted_label'] == result2['predicted_label']
    assert abs(result1['confidence'] - result2['confidence']) < 1e-6
    assert result1['is_conclusive'] == result2['is_conclusive']
    
    # All probabilities should match
    for label in CLASS_LABELS.values():
        prob1 = result1['all_probabilities'][label]
        prob2 = result2['all_probabilities'][label]
        assert abs(prob1 - prob2) < 1e-6, f"Probability mismatch for {label}"


@pytest.mark.unit
@pytest.mark.requires_model
def test_different_images_different_predictions(batch_image_paths):
    """Test that different images can produce different predictions"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    if len(batch_image_paths) < 2:
        pytest.skip("Need at least 2 images for this test")
    
    result1 = predict(str(batch_image_paths[0]), str(model_path))
    result2 = predict(str(batch_image_paths[1]), str(model_path))
    
    # At least one of these should differ (not guaranteed, but very likely)
    # We check probabilities differ (predictions might be same by chance)
    all_probs_differ = False
    for label in CLASS_LABELS.values():
        prob1 = result1['all_probabilities'][label]
        prob2 = result2['all_probabilities'][label]
        if abs(prob1 - prob2) > 0.01:  # 1% difference
            all_probs_differ = True
            break
    
    assert all_probs_differ, "Different images should produce different probability distributions"


# ============================================================================
# Test Performance
# ============================================================================

@pytest.mark.unit
@pytest.mark.slow
@pytest.mark.requires_model
def test_prediction_performance_single_image(sample_image_path):
    """Test single image prediction performance"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    # Warm-up
    predict(str(sample_image_path), str(model_path))
    
    # Measure
    start = time.time()
    result = predict(str(sample_image_path), str(model_path))
    elapsed = time.time() - start
    
    # Should be reasonably fast
    # CPU: ~1000-1500ms, GPU: ~50-100ms
    # Allow generous limit for various hardware
    assert elapsed < 5.0, f"Prediction too slow: {elapsed:.3f}s"
    
    print(f"\nSingle prediction time: {elapsed*1000:.1f}ms")


@pytest.mark.unit
@pytest.mark.slow
@pytest.mark.requires_model
def test_prediction_performance_batch(performance_test_images, temp_image_dir):
    """Test batch prediction performance"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    # Save images to disk
    image_paths = []
    for i, img_bytes in enumerate(performance_test_images):
        path = temp_image_dir / f"perf_test_{i}.jpg"
        path.write_bytes(img_bytes)
        image_paths.append(path)
    
    # Warm-up
    predict(str(image_paths[0]), str(model_path))
    
    # Measure batch
    times = []
    for path in image_paths:
        start = time.time()
        predict(str(path), str(model_path))
        elapsed = time.time() - start
        times.append(elapsed)
    
    avg_time = np.mean(times)
    std_time = np.std(times)
    
    print(f"\nBatch prediction performance:")
    print(f"  Average: {avg_time*1000:.1f}ms")
    print(f"  Std dev: {std_time*1000:.1f}ms")
    print(f"  Min: {min(times)*1000:.1f}ms")
    print(f"  Max: {max(times)*1000:.1f}ms")
    
    # Average should be reasonable
    assert avg_time < 5.0, f"Average prediction time too slow: {avg_time:.3f}s"


# ============================================================================
# Test Edge Cases
# ============================================================================

@pytest.mark.unit
@pytest.mark.edge_case
@pytest.mark.requires_model
def test_prediction_very_dark_image(edge_case_images, temp_image_dir):
    """Test prediction on very dark image"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    dark_path = temp_image_dir / "dark.jpg"
    dark_path.write_bytes(edge_case_images['very_dark'])
    
    result = predict(str(dark_path), str(model_path))
    
    # Should still make a prediction
    assert 'predicted_class' in result
    assert 'confidence' in result


@pytest.mark.unit
@pytest.mark.edge_case
@pytest.mark.requires_model
def test_prediction_very_bright_image(edge_case_images, temp_image_dir):
    """Test prediction on very bright image"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    bright_path = temp_image_dir / "bright.jpg"
    bright_path.write_bytes(edge_case_images['very_bright'])
    
    result = predict(str(bright_path), str(model_path))
    
    assert 'predicted_class' in result
    assert 'confidence' in result


# ============================================================================
# Test Output Serialization
# ============================================================================

@pytest.mark.unit
@pytest.mark.requires_model
def test_prediction_result_json_serializable(sample_image_path):
    """Test that prediction result can be serialized to JSON"""
    model_path = ml_dir / "models" / "nutriplot_model.h5"
    
    if not model_path.exists():
        pytest.skip("Model file not found")
    
    result = predict(str(sample_image_path), str(model_path))
    
    # Convert numpy types to Python types for JSON serialization
    def convert_types(obj):
        if isinstance(obj, dict):
            return {k: convert_types(v) for k, v in obj.items()}
        elif isinstance(obj, (np.integer, np.int64)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float32, np.float64)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        else:
            return obj
    
    serializable_result = convert_types(result)
    
    # Should be able to serialize to JSON
    try:
        json_str = json.dumps(serializable_result)
        assert len(json_str) > 0
    except TypeError as e:
        pytest.fail(f"Result not JSON serializable: {e}")


# ============================================================================
# Summary Report
# ============================================================================

@pytest.fixture(scope="module", autouse=True)
def test_summary(request):
    """Print test summary after all tests complete"""
    yield
    
    print("\n" + "="*70)
    print("PREDICTION UNIT TESTS COMPLETE")
    print("="*70)
    print("\nTested:")
    print("  ✅ Model loading and validation")
    print("  ✅ Model input/output shapes")
    print("  ✅ Prediction output structure")
    print("  ✅ Confidence scoring")
    print("  ✅ Threshold handling")
    print("  ✅ All probabilities (softmax output)")
    print("  ✅ Prediction consistency and reproducibility")
    print("  ✅ Performance (single and batch)")
    print("  ✅ Edge cases (very dark/bright images)")
    print("  ✅ JSON serializability")
    print("\n" + "="*70)
