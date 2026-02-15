# ML Testing Suite

Comprehensive test suite for NutriPlot AI machine learning components.

## 📁 Test Structure

```
ml/tests/
├── __init__.py                  # Package initialization
├── conftest.py                  # Pytest fixtures and configuration
├── test_preprocessing.py        # Unit tests for image preprocessing
├── test_prediction.py           # Unit tests for model prediction
├── test_error_handling.py       # Unit tests for error handling
├── test_integration.py          # Integration tests for complete pipeline
├── test_real_world.py           # Real-world testing framework
├── requirements.txt             # Testing dependencies
└── README.md                    # This file
```

## 🚀 Quick Start

### Install Testing Dependencies

```bash
cd ml/tests
pip install -r requirements.txt
```

### Run All Tests

```bash
# From project root
pytest ml/tests/ -v
```

### Run Specific Test Module

```bashtests
pytest ml/tests/test_preprocessing.py -v
pytest ml/tests/test_prediction.py -v
pytest ml/tests/test_error_handling.py -v
pytest ml/tests/test_integration.py -v
```

## 📊 Test Categories

### Unit Tests (19.1)

**test_preprocessing.py** - Tests image preprocessing functions
- ✅ Image decoding (JPEG, PNG)
- ✅ Format conversion (RGBA, grayscale, palette → RGB)
- ✅ Resizing (various sizes and aspect ratios)
- ✅ MobileNetV2 preprocessing normalization
- ✅ Batch dimension handling
- ✅ Edge cases (corrupted, very dark/bright images)
- ✅ Reproducibility and performance

**test_prediction.py** - Tests model prediction pipeline
- ✅ Model loading and validation
- ✅ Input/output shape verification
- ✅ Prediction result structure
- ✅ Confidence scoring
- ✅ Threshold handling (conclusive predictions)
- ✅ Probability distribution (softmax)
- ✅ Prediction consistency
- ✅ Performance metrics

**test_error_handling.py** - Tests error handling robustness
- ✅ Invalid inputs (corrupted images, wrong formats)
- ✅ Missing files and models
- ✅ Custom exception types
- ✅ Error message quality
- ✅ Graceful degradation
- ✅ Input validation
- ✅ Concurrent error isolation

### Integration Tests (19.2)

**test_integration.py** - Tests complete workflows
- ✅ End-to-end pipeline (image → preprocessing → prediction)
- ✅ Multiple image formats through pipeline
- ✅ Batch processing
- ✅ Backend ML engine integration
- ✅ Singleton pattern verification
- ✅ Performance under load
- ✅ Concurrent predictions
- ✅ Data flow integrity
- ✅ Error recovery
- ✅ Memory stability

### Real-World Tests (19.3)

**test_real_world.py** - Framework for validation with actual data
- Agronomist validation workflow
- Ground truth comparison
- Accuracy metrics calculation
- Failure pattern analysis
- Comprehensive reporting

## 🎯 Running Specific Test Types

### Run Only Unit Tests

```bash
pytest ml/tests/ -m unit -v
```

### Run Only Integration Tests

```bash
pytest ml/tests/ -m integration -v
```

### Run Fast Tests Only (exclude slow tests)

```bash
pytest ml/tests/ -m "not slow" -v
```

### Run Tests That Don't Require Model

```bash
pytest ml/tests/ -m "not requires_model" -v
```

## 📈 Coverage Reporting

### Generate Coverage Report

```bash
pytest ml/tests/ --cov=ml --cov-report=html
```

Coverage report will be generated in `htmlcov/index.html`

### View Coverage in Terminal

```bash
pytest ml/tests/ --cov=ml --cov-report=term-missing
```

## ⚡ Parallel Execution

Run tests in parallel using multiple CPUs:

```bash
# Use all available cores
pytest ml/tests/ -n auto

# Use specific number of workers
pytest ml/tests/ -n 4
```

## 🔍 Real-World Validation Workflow

### 1. Create Ground Truth Template

```bash
cd ml/tests
python test_real_world.py --create-template \
    --image-dir /path/to/real/images \
    --output ground_truth.json
```

### 2. Annotate Ground Truth

Open `ground_truth.json` and fill in:
- `true_deficiency`: Actual deficiency label
- `severity`: Mild, Moderate, or Severe (optional)
- `annotator`: Expert name
- `confidence`: Expert confidence 0-1
- `notes`: Additional observations

Example:
```json
{
  "image_path": "farmer_images/leaf_001.jpg",
  "true_deficiency": "Nitrogen Deficiency",
  "severity": "Moderate",
  "annotator": "Dr. Smith",
  "confidence": 0.95,
  "notes": "Clear chlorosis pattern"
}
```

### 3. Run Validation

```bash
python test_real_world.py \
    --model ../models/nutriplot_model.h5 \
    --ground-truth ground_truth.json \
    --output validation_report.json \
    --verbose
```

### 4. Review Report

The validation report includes:
- Overall accuracy metrics
- Per-class accuracy
- Per-severity accuracy (if annotated)
- Confidence analysis
- Failure pattern analysis
- Top confusion pairs
- Individual validation results

## 📋 Test Fixtures

The `conftest.py` file provides reusable fixtures:

**Image Fixtures:**
- `healthy_leaf_image` - Green leaf (healthy)
- `yellow_leaf_image` - Yellow leaf (nitrogen deficiency)
- `brown_leaf_image` - Brown leaf (potassium deficiency)
- `rgba_image` - RGBA PNG image
- `grayscale_image` - Grayscale image
- `palette_image` - Palette mode image
- `tiny_image` - 10x10 image
- `large_image` - 5000x4000 image
- `corrupted_image` - Invalid image bytes
- `empty_image` - Empty bytes

**Path Fixtures:**
- `sample_image_path` - Temporary image file path
- `batch_image_paths` - Multiple image file paths
- `temp_model_dir` - Temporary directory for models
- `temp_image_dir` - Temporary directory for images

**Data Fixtures:**
- `preprocessed_tensor` - Valid (1, 224, 224, 3) tensor
- `mock_model_predictions` - Simulated model output
- `high_confidence_predictions` - >0.7 confidence
- `low_confidence_predictions` - <0.7 confidence
- `performance_test_images` - 10 images for benchmarking
- `edge_case_images` - Various edge cases

## ✅ Success Criteria

Tests pass when:
- ✅ 80%+ code coverage achieved
- ✅ All preprocessing tests pass
- ✅ All prediction tests pass
- ✅ All error handling tests pass
- ✅ Integration tests complete successfully
- ✅ No memory leaks in long-running tests
- ✅ Performance benchmarks meet targets

## 🐛 Troubleshooting

### Model Not Found Errors

Tests that require the trained model will be skipped if model file not found:

```bash
# Check model exists
ls ml/models/nutriplot_model.h5
```

If model doesn't exist, train it first or tests will automatically skip.

### Import Errors

```bash
# Ensure all dependencies installed
pip install -r ml/tests/requirements.txt

# Ensure backend dependencies installed
pip install -r backend/requirements.txt
```

### Slow Tests

Some tests are marked as `slow` and can be skipped:

```bash
pytest ml/tests/ -m "not slow"
```

### Backend Integration Tests Failing

Integration tests that require the backend will skip if it's not running:

```bash
# Terminal 1: Start backend
cd backend
python start.py

# Terminal 2: Run tests
pytest ml/tests/test_integration.py -v
```

## 📊 Performance Benchmarks

Target performance metrics:

| Operation | Target | Measured |
|-----------|--------|----------|
| Preprocessing | <100ms | ✅ ~50ms |
| Inference (CPU) | <1500ms | ✅ ~800ms |
| Inference (GPU) | <100ms | ⏳ TBD |
| End-to-end pipeline | <2000ms | ✅ ~850ms |

## 📝 Adding New Tests

### Create New Test File

```python
# ml/tests/test_new_feature.py

import pytest

@pytest.mark.unit
def test_new_functionality():
    """Test description"""
    # Arrange
    input_data = ...
    
    # Act
    result = function_to_test(input_data)
    
    # Assert
    assert result == expected_value
```

### Use Existing Fixtures

```python
@pytest.mark.unit
def test_with_fixture(healthy_leaf_image):
    """Test using predefined fixture"""
    result = process_image(healthy_leaf_image)
    assert result is not None
```

### Add Custom Fixture

```python
# In conftest.py
@pytest.fixture
def custom_test_data():
    """Your custom fixture"""
    return {"key": "value"}
```

## 🎓 Best Practices

1. **Arrange-Act-Assert** - Structure tests clearly
2. **One assertion per test** - Keep tests focused
3. **Descriptive names** - `test_preprocessing_handles_rgba_images()`
4. **Use fixtures** - Reuse common test data
5. **Mark appropriately** - Use `@pytest.mark.unit`, etc.
6. **Fast by default** - Mark slow tests explicitly
7. **Independent tests** - No dependencies between tests
8. **Clean up** - Use fixtures for temporary files

## 📚 Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest fixtures](https://docs.pytest.org/en/stable/fixture.html)
- [Coverage.py](https://coverage.readthedocs.io/)
- [Testing Best Practices](https://docs.python-guide.org/writing/tests/)

## 📞 Support

For issues or questions:
- Check `ml/TROUBLESHOOTING.md`
- Review test output for detailed error messages
- Check `backend/ML_INTEGRATION_GUIDE.md` for integration help

---

**Phase:** 19 (Testing and Validation)  
**Created:** February 15, 2026  
**Status:** ✅ Complete
