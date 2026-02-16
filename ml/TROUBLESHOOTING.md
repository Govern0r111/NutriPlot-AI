# ML Model Troubleshooting Guide

**NutriPlot AI - Nutrient Deficiency Detection**  
**Version:** 1.0  
**Last Updated:** February 15, 2026  
**Audience:** Backend Engineers, DevOps, Support Team

---

## 📋 Table of Contents

1. [Quick Diagnostics](#quick-diagnostics)
2. [Common Issues](#common-issues)
3. [Error Messages Reference](#error-messages-reference)
4. [Performance Issues](#performance-issues)
5. [Deployment Issues](#deployment-issues)
6. [Testing Issues](#testing-issues)
7. [Data Issues](#data-issues)
8. [Integration Issues](#integration-issues)
9. [Advanced Debugging](#advanced-debugging)
10. [Emergency Procedures](#emergency-procedures)

---

## Quick Diagnostics

### Health Check Commands

```bash
# 1. Check if Python can import TensorFlow
python -c "import tensorflow as tf; print(f'TensorFlow {tf.__version__}')"
# Expected: TensorFlow 2.15.0 (or higher)

# 2. Check if model file exists
ls -lh backend/models/nutriplot_model.h5
# Expected: ~11.5 MB file

# 3. Quick prediction test
cd backend
python -c "
from services.ml_engine import predict_deficiency
import requests

# Download test image
response = requests.get('https://via.placeholder.com/224/228B22/FFFFFF?text=Healthy')
result = predict_deficiency(response.content)
print(f'✅ Prediction works: {result[\"deficiency\"]} ({result[\"confidence\"]:.2%})')
"

# 4. Run backend ML health endpoint
curl http://localhost:8000/api/ml/health
# Expected: {"status": "healthy", "model_loaded": true}

# 5. Check backend logs for ML errors
tail -n 50 logs/ml_predictions.log | grep ERROR
```

### Common Symptoms → Solutions

| Symptom | Likely Cause | Quick Fix |
|---------|--------------|-----------|
| ❌ "No module named 'tensorflow'" | TensorFlow not installed | `pip install tensorflow>=2.15.0` |
| ❌ "Model file not found" | Model not in backend folder | Copy model from `ml/models/` to `backend/models/` |
| ⏱️ Predictions very slow (>5s) | Large input images | Resize images before upload (frontend) |
| 🔴 "Cannot identify image file" | Corrupted image upload | Validate image format (JPEG/PNG) |
| ⚠️ Low confidence (<70%) | Ambiguous image | Request better lighting/angle, manual review |
| 💥 Backend crash on prediction | Out of memory | Reduce batch size, restart backend |

---

## Common Issues

### Issue 1: "No module named 'tensorflow'"

**Full Error:**
```
ModuleNotFoundError: No module named 'tensorflow'
```

**Cause:**
TensorFlow is not installed in the Python environment

**Solution:**

```bash
# Install TensorFlow
pip install tensorflow>=2.15.0

# Verify installation
python -c "import tensorflow as tf; print(tf.__version__)"

# If using venv (recommended)
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

**Prevention:**
- Always use virtual environment
- Run `pip install -r requirements.txt` after cloning
- Add TensorFlow to CI/CD dependency checks

---

### Issue 2: "Model file not found"

**Full Error:**
```
OSError: [Errno 2] No such file or directory: './models/nutriplot_model.h5'
```

**Cause:**
Model file missing from backend directory

**Solution:**

```bash
# Check if model exists in ML folder
ls -lh ml/models/nutriplot_model_v1.h5

# Copy to backend
cp ml/models/nutriplot_model_v1.h5 backend/models/nutriplot_model.h5

# Verify copy
ls -lh backend/models/nutriplot_model.h5
# Expected: 11.5 MB file

# Alternative: Symlink (Linux/Mac)
ln -s ../../ml/models/nutriplot_model_v1.h5 backend/models/nutriplot_model.h5
```

**Prevention:**
- Add model file to deployment checklist
- Use environment variable for model path
- Add model existence check to startup script

**Environment Variable (Recommended):**
```python
# backend/config.py
import os

MODEL_PATH = os.getenv(
    'MODEL_PATH',
    default='./models/nutriplot_model.h5'
)

# .env
MODEL_PATH=/path/to/nutriplot_model_v1.h5
```

---

### Issue 3: "Cannot identify image file"

**Full Error:**
```
PIL.UnidentifiedImageError: cannot identify image file <_io.BytesIO object at 0x...>
```

**Cause:**
- Corrupted image file
- Invalid image format
- Truncated upload
- Non-image file uploaded

**Solution:**

**Backend Validation (Add to route):**
```python
from PIL import Image
from io import BytesIO

async def predict_endpoint(file: UploadFile):
    # Read image bytes
    image_bytes = await file.read()
    
    # Validate image before processing
    try:
        img = Image.open(BytesIO(image_bytes))
        img.verify()  # Check if image is corrupted
        
        # Re-open after verify (verify moves file pointer)
        img = Image.open(BytesIO(image_bytes))
        
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={
                "error": "Invalid or corrupted image file",
                "details": str(e)
            }
        )
    
    # Proceed with prediction
    result = predict_deficiency(image_bytes)
    return result
```

**Frontend Validation:**
```javascript
// Validate before upload
const validFormats = ['image/jpeg', 'image/png', 'image/jpg'];

const handleFileUpload = (file) => {
  if (!validFormats.includes(file.type)) {
    alert('Please upload JPEG or PNG image');
    return;
  }
  
  if (file.size > 10 * 1024 * 1024) {  // 10 MB
    alert('Image too large. Maximum 10 MB');
    return;
  }
  
  // Proceed with upload
  uploadImage(file);
};
```

**Testing:**
```bash
# Test with valid image
curl -X POST http://localhost:8000/api/ml/predict \
  -F "file=@test.jpg"

# Test with invalid file
curl -X POST http://localhost:8000/api/ml/predict \
  -F "file=@not_an_image.txt"
# Should return 400 error
```

---

### Issue 4: Predictions are slow (>5 seconds)

**Symptoms:**
- Individual predictions taking >5 seconds
- Timeout errors on frontend
- Poor user experience

**Diagnostic:**

```python
# Add timing to ML engine
import time

def predict_deficiency(image_data: bytes):
    start = time.time()
    
    # Preprocessing
    t1 = time.time()
    preprocessed = preprocess_image(image_data)
    preprocess_time = (time.time() - t1) * 1000
    
    # Inference
    t2 = time.time()
    predictions = model.predict(preprocessed, verbose=0)
    inference_time = (time.time() - t2) * 1000
    
    total_time = (time.time() - start) * 1000
    
    logger.info(f"Timing: preprocess={preprocess_time:.0f}ms, "
                f"inference={inference_time:.0f}ms, total={total_time:.0f}ms")
```

**Common Causes & Solutions:**

**1. Large Input Images (>5 MB)**

```bash
# Check image size
ls -lh uploaded_image.jpg
# If >5 MB, resize before upload

# Frontend resize (before upload)
const resizeImage = (file, maxDimension = 2048) => {
  return new Promise((resolve) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      const img = new Image();
      img.onload = () => {
        const canvas = document.createElement('canvas');
        let width = img.width;
        let height = img.height;
        
        // Resize if needed
        if (width > maxDimension || height > maxDimension) {
          if (width > height) {
            height = (height / width) * maxDimension;
            width = maxDimension;
          } else {
            width = (width / height) * maxDimension;
            height = maxDimension;
          }
        }
        
        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext('2d');
        ctx.drawImage(img, 0, 0, width, height);
        
        canvas.toBlob(resolve, 'image/jpeg', 0.85);  // 85% quality
      };
      img.src = e.target.result;
    };
    reader.readAsDataURL(file);
  });
};
```

**2. CPU at Maximum Capacity**

```bash
# Check CPU usage
top  # Linux
htop  # Better alternative
# Windows: Task Manager

# If CPU at 100%, consider:
# - Reduce concurrent requests (backend rate limiting)
# - Use GPU inference (if available)
# - Scale horizontally (multiple backend instances)
```

**3. First Prediction Slow (Model Loading)**

```python
# Warm up model on startup
def startup_event():
    """Warm up ML model on backend startup"""
    from services.ml_engine import MLEngine
    
    # Create dummy image
    dummy_image = Image.new('RGB', (224, 224), color=(0, 255, 0))
    dummy_bytes = BytesIO()
    dummy_image.save(dummy_bytes, format='JPEG')
    
    # Trigger model load
    engine = MLEngine()
    _ = engine.predict(dummy_bytes.getvalue())
    
    logger.info("✅ ML model warmed up and ready")

# FastAPI
@app.on_event("startup")
async def on_startup():
    startup_event()
```

**4. Inefficient Preprocessing**

```python
# Optimize resizing
from PIL import Image

# BAD: Multiple conversions
img = Image.open(BytesIO(image_data))
img = img.resize((224, 224), Image.BICUBIC)  # Slow method
img_array = np.array(img)

# GOOD: Efficient conversion
img = Image.open(BytesIO(image_data))
img = img.resize((224, 224), Image.LANCZOS)  # Fast, high-quality
img_array = np.array(img, dtype=np.float32)  # Direct dtype
```

**Performance Targets:**
- Preprocessing: <100ms
- Inference: <1500ms
- Total: <2000ms (2 seconds)

---

### Issue 5: Low Confidence Predictions (<70%)

**Symptoms:**
- Many predictions have `is_conclusive: false`
- Confidence scores consistently below 70%
- Users receiving "manual review recommended" warnings

**Diagnostic:**

```python
# Analyze low-confidence predictions
from collections import defaultdict

low_conf_analysis = defaultdict(list)

for result in recent_predictions:
    if result['confidence'] < 0.7:
        low_conf_analysis['deficiency'].append(result['deficiency'])
        low_conf_analysis['confidence'].append(result['confidence'])
        
# Find patterns
print(f"Low confidence rate: {len(low_conf_analysis) / len(recent_predictions):.1%}")
print(f"Most uncertain class: {max(set(low_conf_analysis['deficiency']), key=low_conf_analysis['deficiency'].count)}")
```

**Common Causes:**

**1. Poor Image Quality**
- Blurry images
- Bad lighting (too dark/bright)
- Wrong angle (not leaf-centric)
- Background clutter

**Solution:**
```markdown
# User Guidelines (Display in UI)

📸 **Tips for Better Predictions:**

✅ DO:
- Use natural daylight or bright indoor lighting
- Focus on a single leaf (fill the frame)
- Hold camera steady (avoid blur)
- Capture both sides if uncertain
- Use clean background (white paper)

❌ DON'T:
- Upload blurry or dark images
- Include multiple leaves in one image
- Use flash photography (creates glare)
- Upload screenshots (use original image)
```

**2. Ambiguous Deficiency**
- Borderline deficiency (early stage)
- Multiple deficiencies present
- Similar-looking deficiencies

**Solution:**
- Flag for expert agronomist review
- Collect as training data for model improvement
- Request additional angles/context

**3. Out-of-Distribution Images**
- Different crop type (not tomato/pepper)
- Non-leaf image uploaded
- Artificial/synthetic images

**Solution:**
```python
# Add OOD detection (future enhancement)
def detect_out_of_distribution(all_predictions: dict) -> bool:
    """Check if prediction probabilities are unusually flat"""
    probs = list(all_predictions.values())
    
    # If all probabilities similar (flat distribution), likely OOD
    max_prob = max(probs)
    mean_prob = sum(probs) / len(probs)
    
    # Threshold: max probability <2x mean (adjust based on data)
    return max_prob < (2 * mean_prob)

# Usage
if detect_out_of_distribution(result['all_predictions']):
    result['warning'] = "Image may not be a leaf. Please upload a clear leaf image."
```

**4. Model Drift (Performance Degradation)**
- Model hasn't seen recent data patterns
- Seasonal variations
- New deficiency manifestations

**Solution:**
- Review monthly monitoring metrics (Phase 17)
- Retrain model with recent data (quarterly)
- Reactive retraining if accuracy drops below 85%

---

### Issue 6: Backend Crashes on Prediction

**Symptoms:**
- Backend process terminates during prediction
- "500 Internal Server Error" with no response
- Out of Memory (OOM) errors

**Diagnostic:**

```bash
# Check backend logs
tail -n 100 logs/backend.log | grep -i "error\|exception\|killed"

# Check system memory
free -h  # Linux
vm_stat  # Mac
# Windows: Task Manager → Performance → Memory

# Check OOM killer (Linux)
dmesg | grep -i "out of memory\|oom"
```

**Common Causes:**

**1. Out of Memory (OOM)**

```python
# Monitor memory usage
import psutil
import os

def log_memory_usage():
    process = psutil.Process(os.getpid())
    mem_mb = process.memory_info().rss / 1024 / 1024
    logger.info(f"Memory usage: {mem_mb:.1f} MB")

# Call periodically
@app.middleware("http")
async def log_memory(request, call_next):
    if request.url.path == "/api/ml/predict":
        log_memory_usage()
    response = await call_next(request)
    return response
```

**Solution:**

```python
# Limit model memory growth (TensorFlow)
import tensorflow as tf

gpus = tf.config.list_physical_devices('GPU')
if gpus:
    for gpu in gpus:
        tf.config.experimental.set_memory_growth(gpu, True)

# OR set memory limit
tf.config.set_logical_device_configuration(
    gpus[0],
    [tf.config.LogicalDeviceConfiguration(memory_limit=2048)]  # 2 GB
)
```

```python
# Garbage collection after predictions
import gc

prediction_count = 0

def predict_with_gc(image_data):
    global prediction_count
    
    result = predict_deficiency(image_data)
    
    prediction_count += 1
    if prediction_count % 100 == 0:
        gc.collect()
        logger.info(f"Garbage collection triggered after {prediction_count} predictions")
    
    return result
```

**2. Unhandled Exceptions**

```python
# Catch-all exception handler
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error during prediction",
            "message": "Please try again or contact support"
        }
    )
```

**3. TensorFlow Thread Conflicts**

```python
# Configure TensorFlow threading
import os

# Limit TensorFlow threads (prevents resource exhaustion)
os.environ['TF_NUM_INTEROP_THREADS'] = '2'
os.environ['TF_NUM_INTRAOP_THREADS'] = '4'

# Must be set BEFORE importing TensorFlow
import tensorflow as tf
```

---

## Error Messages Reference

### Complete Error Catalog

| Error Message | HTTP Code | Cause | Solution |
|---------------|-----------|-------|----------|
| **"Model file not found"** | 503 | Model .h5 file missing | Copy model to backend/models/ |
| **"Cannot identify image file"** | 400 | Corrupted/invalid image | Validate image format, re-upload |
| **"Image too small (<50x50)"** | 400 | Image dimensions invalid | Upload larger image |
| **"Image too large (>8192x8192)"** | 400 | Image dimensions excessive | Resize image before upload |
| **"No module named 'tensorflow'"** | 500 | TensorFlow not installed | pip install tensorflow>=2.15.0 |
| **"ML model not loaded"** | 503 | Model failed to load | Check model file, restart backend |
| **"Prediction failed"** | 500 | Inference error | Check logs, verify image format |
| **"Request timeout"** | 504 | Prediction too slow | Resize image, check backend performance |

### Custom Exception Mapping

```python
# services/ml_engine.py

class MLError(Exception):
    """Base ML exception"""
    http_code = 500
    user_message = "ML processing error"

class ModelNotLoadedError(MLError):
    http_code = 503
    user_message = "ML model is not ready. Please try again in a moment."

class CorruptedImageError(MLError):
    http_code = 400
    user_message = "Image file is corrupted or invalid format."

class InvalidImageDimensionsError(MLError):
    http_code = 400
    user_message = "Image dimensions are outside acceptable range."

class InferenceError(MLError):
    http_code = 500
    user_message = "Failed to process image. Please try again."

# Route handler
@router.post("/predict")
async def predict(file: UploadFile):
    try:
        result = predict_deficiency(await file.read())
        return result
    except MLError as e:
        return JSONResponse(
            status_code=e.http_code,
            content={"error": e.user_message}
        )
```

---

## Performance Issues

### Benchmark Expected Performance

| Metric | CPU (Typical) | GPU (Optional) | Target |
|--------|---------------|----------------|--------|
| **Preprocessing** | 50-100ms | 10-30ms | <100ms |
| **Inference** | 700-1000ms | 20-50ms | <1500ms |
| **Total** | 800-1100ms | 30-80ms | <2000ms |
| **Throughput** | 1-2 images/sec | 15-25 images/sec | >0.5/sec |

### Performance Monitoring

```python
# services/ml_engine.py

import time
from collections import deque

class PerformanceMonitor:
    def __init__(self, window_size=100):
        self.preprocess_times = deque(maxlen=window_size)
        self.inference_times = deque(maxlen=window_size)
        self.total_times = deque(maxlen=window_size)
    
    def record(self, preprocess_ms, inference_ms, total_ms):
        self.preprocess_times.append(preprocess_ms)
        self.inference_times.append(inference_ms)
        self.total_times.append(total_ms)
    
    def get_stats(self):
        return {
            "avg_preprocess_ms": sum(self.preprocess_times) / len(self.preprocess_times),
            "avg_inference_ms": sum(self.inference_times) / len(self.inference_times),
            "avg_total_ms": sum(self.total_times) / len(self.total_times),
            "count": len(self.total_times)
        }

# Global monitor
perf_monitor = PerformanceMonitor()

# In predict function
t_start = time.time()
preprocessed = preprocess_image(image_data)
t_preprocess = (time.time() - t_start) * 1000

t_inference_start = time.time()
predictions = model.predict(preprocessed, verbose=0)
t_inference = (time.time() - t_inference_start) * 1000

t_total = (time.time() - t_start) * 1000

perf_monitor.record(t_preprocess, t_inference, t_total)

# Endpoint to check performance
@router.get("/ml/performance")
def get_performance():
    return perf_monitor.get_stats()
```

### Performance Optimization Checklist

- [ ] **Reduce image size before upload** (frontend resize to 2048px max)
- [ ] **Enable GPU if available** (install tensorflow-gpu)
- [ ] **Warm up model on startup** (avoid first-prediction latency)
- [ ] **Enable TensorFlow optimizations** (XLA, mixed precision)
- [ ] **Use batch predictions** (if processing multiple images)
- [ ] **Monitor memory leaks** (use garbage collection)
- [ ] **Optimize preprocessing** (use LANCZOS resize, direct dtype)
- [ ] **Cache model in memory** (singleton pattern)
- [ ] **Profile slow predictions** (check timing logs)

---

## Deployment Issues

### Issue: Model Not Loading in Production

**Symptoms:**
- Works locally, fails in production
- "Model file not found" in production

**Diagnostic:**

```bash
# Check deployment environment
echo $MODEL_PATH
ls -lh backend/models/

# Check permissions
ls -l backend/models/nutriplot_model.h5
# Should be readable by backend user

# Check Python environment
which python
pip list | grep tensorflow
```

**Solutions:**

**1. Model Not Included in Deployment**

```dockerfile
# Dockerfile - Ensure model is copied
FROM python:3.9

WORKDIR /app

# Copy model file
COPY backend/models/nutriplot_model.h5 /app/models/
COPY backend/ /app/

RUN pip install -r requirements.txt

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**2. Incorrect Model Path**

```python
# Use environment variable
import os

MODEL_PATH = os.getenv('MODEL_PATH', '/app/models/nutriplot_model.h5')

# Verify on startup
if not os.path.exists(MODEL_PATH):
    logger.error(f"❌ Model file not found at {MODEL_PATH}")
    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")

logger.info(f"✅ Model file found at {MODEL_PATH}")
```

**3. Permission Issues**

```bash
# Fix permissions
chmod 644 backend/models/nutriplot_model.h5

# Check owner
chown backend_user:backend_group backend/models/nutriplot_model.h5
```

---

### Issue: TensorFlow Version Mismatch

**Symptoms:**
- "Model was saved with Keras version X, but loaded with Y"
- Prediction errors or crashes
- Incompatibility warnings

**Diagnostic:**

```bash
# Check TensorFlow version
python -c "import tensorflow as tf; print(tf.__version__)"

# Check Keras version
python -c "import tensorflow as tf; print(tf.keras.__version__)"

# Check model metadata (if accessible)
python -c "
import h5py
with h5py.File('backend/models/nutriplot_model.h5', 'r') as f:
    print(f.attrs.get('keras_version'))
    print(f.attrs.get('backend'))
"
```

**Solution:**

```bash
# Install exact version used for training
pip install tensorflow==2.15.0

# Verify
python -c "import tensorflow as tf; print(tf.__version__)"

# Update requirements.txt
echo "tensorflow==2.15.0" >> requirements.txt
```

---

## Testing Issues

### Issue: Tests Failing After Changes

**Diagnostic:**

```bash
# Run all tests with verbose output
pytest ml/tests/ -v

# Run specific test file
pytest ml/tests/test_preprocessing.py -v

# Run specific test
pytest ml/tests/test_prediction.py::test_predict_returns_dict -v

# Show full error output
pytest ml/tests/ -vv --tb=long
```

**Common Causes:**

**1. Model File Missing**

```bash
# Check model exists for tests
ls -lh ml/models/nutriplot_model_v1.h5

# If missing, copy from training
cp /path/to/trained/model.h5 ml/models/nutriplot_model_v1.h5
```

**2. Fixture Issues**

```python
# Verify fixtures work
pytest ml/tests/test_preprocessing.py::test_preprocess_valid_jpeg -v -s

# If fixture fails, check conftest.py
# Ensure all imports are correct
```

**3. TensorFlow Import Errors**

```bash
# Install test dependencies
cd ml/tests
pip install -r requirements.txt
```

---

## Data Issues

### Issue: Training Data Corruption

**Diagnostic:**

```python
# Scan training directory for corrupted images
from PIL import Image
import os

corrupt_images = []

for root, dirs, files in os.walk('ml/data/train/'):
    for file in files:
        if file.endswith(('.jpg', '.jpeg', '.png')):
            path = os.path.join(root, file)
            try:
                img = Image.open(path)
                img.verify()
            except Exception as e:
                corrupt_images.append((path, str(e)))
                print(f"❌ Corrupt: {path}")

print(f"\nFound {len(corrupt_images)} corrupted images")
```

**Solution:**

```bash
# Remove corrupted images
for path in corrupt_images:
    rm "$path"

# Or move to quarantine folder
mkdir -p ml/data/corrupted
for path in corrupt_images:
    mv "$path" ml/data/corrupted/
```

---

## Integration Issues

### Issue: Backend Can't Import ML Service

**Symptoms:**
- `ModuleNotFoundError: No module named 'services.ml_engine'`
- Import errors in backend

**Diagnostic:**

```bash
# Check file exists
ls -lh backend/services/ml_engine.py

# Check __init__.py exists
ls backend/services/__init__.py

# Test import manually
cd backend
python -c "from services.ml_engine import predict_deficiency"
```

**Solution:**

```bash
# Ensure __init__.py exists
touch backend/services/__init__.py

# Check PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/backend"

# Or run from backend directory
cd backend
python main.py
```

---

## Advanced Debugging

### Enable Debug Logging

```python
# backend/services/ml_engine.py

import logging

# Set to DEBUG level
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# In functions
logger.debug(f"Image shape after preprocessing: {img_array.shape}")
logger.debug(f"Raw predictions: {predictions}")
logger.debug(f"Confidence: {confidence}")
```

### Inspect Model Architecture

```python
# Check model structure
import tensorflow as tf

model = tf.keras.models.load_model('backend/models/nutriplot_model.h5')

# Print summary
model.summary()

# Check input/output shapes
print(f"Input shape: {model.input_shape}")
print(f"Output shape: {model.output_shape}")

# Check layers
for layer in model.layers:
    print(f"{layer.name}: {layer.output_shape}")
```

### Profile Prediction Performance

```python
import cProfile
import pstats
from io import StringIO

def profile_prediction():
    profiler = cProfile.Profile()
    profiler.enable()
    
    # Run prediction
    with open('test_image.jpg', 'rb') as f:
        result = predict_deficiency(f.read())
    
    profiler.disable()
    
    # Print stats
    s = StringIO()
    ps = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
    ps.print_stats(20)  # Top 20 slowest functions
    print(s.getvalue())

profile_prediction()
```

---

## Emergency Procedures

### Procedure 1: Model Rollback

**When:** Current model is performing poorly, needs immediate rollback

```bash
# 1. Backup current model
cd backend/models
cp nutriplot_model.h5 nutriplot_model_backup.h5

# 2. Restore previous version
cp nutriplot_model_v1.h5 nutriplot_model.h5

# 3. Restart backend
sudo systemctl restart nutriplot-backend

# 4. Verify predictions
curl -X POST http://localhost:8000/api/ml/predict \
  -F "file=@test_image.jpg"

# 5. Check logs
tail -f logs/backend.log
```

### Procedure 2: Disable ML Predictions (Graceful Degradation)

**When:** ML service is completely broken, need to keep backend running

```python
# backend/routes/ml_routes.py

# Add feature flag
ML_ENABLED = os.getenv('ML_ENABLED', 'true').lower() == 'true'

@router.post("/predict")
async def predict(file: UploadFile):
    if not ML_ENABLED:
        return JSONResponse(
            status_code=503,
            content={
                "error": "ML service temporarily unavailable",
                "message": "Manual review required. Please contact support."
            }
        )
    
    # Normal prediction logic
    ...
```

```bash
# Disable ML
export ML_ENABLED=false

# Restart backend
sudo systemctl restart nutriplot-backend
```

### Procedure 3: Emergency Model Retrain

**When:** Model accuracy drops below 85%, immediate action needed

```bash
# 1. Collect recent data
# Ensure new training data in ml/data/

# 2. Open Google Colab
# Open ml/notebooks/model_training.ipynb

# 3. Upload new data to Colab
# Follow Phase 17 retraining guide

# 4. Train model (30 min)
# Follow notebook cells

# 5. Download new model (.h5 file)
# Save to ml/models/nutriplot_model_v2.h5

# 6. Test locally
cd ml
python scripts/inference.py --image test_image.jpg --model models/nutriplot_model_v2.h5

# 7. Deploy to backend
cp ml/models/nutriplot_model_v2.h5 backend/models/nutriplot_model.h5

# 8. Restart backend
sudo systemctl restart nutriplot-backend

# 9. Run test suite
pytest ml/tests/ -m integration

# 10. Monitor logs
tail -f logs/ml_predictions.log
```

---

## Contact & Support

### Getting Help

**Escalation Path:**
1. Check this troubleshooting guide
2. Search backend logs (`logs/ml_predictions.log`)
3. Run diagnostic commands (Quick Diagnostics section)
4. Check GitHub issues (if open source)
5. Contact ML team lead
6. Emergency: Disable ML predictions (Procedure 2)

**Useful Logs:**
- `logs/ml_predictions.log` - ML prediction logs
- `logs/backend.log` - General backend logs
- `logs/errors.log` - Error logs

**Documentation:**
- [ML README](../ml/README.md)
- [ML Integration Guide](../backend/ML_INTEGRATION_GUIDE.md)
- [Testing Guide](../ml/tests/README.md)
- [Team Presentation](TEAM_PRESENTATION.md)
- [Architecture Decisions](ARCHITECTURE_DECISIONS.md)

**Experimentation:**
- [Experiment Log](../ml/EXPERIMENT_LOG.md) - Training history
- [Model Card](../ml/docs/model_card.md) - Model details

---

**Last Updated:** February 15, 2026  
**Document Version:** 1.0  
**Maintainer:** ML Engineering Team
