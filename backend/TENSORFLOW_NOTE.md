# TensorFlow Installation Note

## ⚠️ Python 3.13 Compatibility Issue

TensorFlow 2.17.0 does not currently support Python 3.13.12.

### Current Setup
- **Python Version**: 3.13.12
- **TensorFlow**: Not compatible (installation failed silently)

### Solutions

#### Option 1: Use Python 3.11 for ML Model (Recommended)
Create a separate virtual environment with Python 3.11 specifically for ML model training and inference:

```bash
# Install Python 3.11 from python.org
# Create new venv with Python 3.11
py -3.11 -m venv venv-ml
.\venv-ml\Scripts\Activate.ps1
pip install tensorflow==2.17.0
```

#### Option 2: Wait for TensorFlow Support
TensorFlow team is working on Python 3.13 support. Check for updates:
- TensorFlow GitHub: https://github.com/tensorflow/tensorflow
- Release notes: https://github.com/tensorflow/tensorflow/releases

#### Option 3: Use TensorFlow in Docker
Run ML inference in a Docker container with Python 3.11:
```dockerfile
FROM python:3.11-slim
RUN pip install tensorflow==2.17.0
```

### Temporary Workaround for Development

For now, you can:
1. Develop the backend API without ML integration
2. Mock the ML prediction function
3. Integrate actual TensorFlow model later when compatibility is resolved

### Mock ML Function (for testing)

Add to `services/ml_engine.py`:
```python
def predict_deficiency(image_bytes):
    """Mock ML prediction for development"""
    return {
        "class": "nitrogen_deficiency",
        "confidence": 0.85,
        "note": "Using mock prediction - TensorFlow not available"
    }
```

### Status
- **All other dependencies**: ✅ Installed successfully
- **TensorFlow**: ⚠️ Pending Python 3.13 support

**Last Updated**: February 8, 2026
