# Backend Integration Verification Guide

**NutriPlot AI - ML Model Integration**  
**Version:** 1.0  
**Last Updated:** February 15, 2026  
**Purpose:** Verify backend team can independently run and maintain ML model

---

## 🎯 Verification Objectives

This guide ensures the backend team can:
- ✅ Load and run the ML model independently
- ✅ Make predictions via API endpoints
- ✅ Debug common ML issues
- ✅ Monitor ML performance
- ✅ Deploy ML updates
- ✅ Understand error handling

**Estimated Time:** 1-2 hours

---

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] **Backend repository cloned**
  ```bash
  git clone <repo-url>
  cd NutriPlot-AI
  ```

- [ ] **Python 3.9+ installed**
  ```bash
  python --version  # Should show 3.9 or higher
  ```

- [ ] **Virtual environment created**
  ```bash
  cd backend
  python -m venv venv
  source venv/bin/activate  # Linux/Mac
  # or
  venv\Scripts\activate  # Windows
  ```

- [ ] **Dependencies installed**
  ```bash
  pip install -r requirements.txt
  ```

- [ ] **TensorFlow verified**
  ```bash
  python -c "import tensorflow as tf; print(f'TensorFlow {tf.__version__}')"
  # Expected: TensorFlow 2.15.0 or higher
  ```

- [ ] **ML model file present**
  ```bash
  ls -lh models/nutriplot_model.h5
  # Expected: 11.5 MB file
  ```
  If missing:
  ```bash
  cp ../ml/models/nutriplot_model_v1.h5 models/nutriplot_model.h5
  ```

- [ ] **Database running** (PostgreSQL + PostGIS)
  ```bash
  psql -h localhost -U nutriplot_user -d nutriplot_db -c "SELECT version();"
  ```

- [ ] **Environment variables set**
  ```bash
  # .env file should contain:
  # DATABASE_URL=postgresql://...
  # SECRET_KEY=...
  # MODEL_PATH=./models/nutriplot_model.h5
  ```

---

## Part 1: Standalone ML Testing (No Backend)

### Test 1.1: Direct Model Loading

**Goal:** Load model directly using TensorFlow

```bash
cd backend
python
```

```python
import tensorflow as tf
import numpy as np

# Load model
model = tf.keras.models.load_model('models/nutriplot_model.h5')

print("✅ Model loaded successfully!")
print(f"Input shape: {model.input_shape}")   # Expected: (None, 224, 224, 3)
print(f"Output shape: {model.output_shape}") # Expected: (None, 11)

# Test with random input
random_input = np.random.rand(1, 224, 224, 3).astype(np.float32)
predictions = model.predict(random_input, verbose=0)

print(f"Predictions shape: {predictions.shape}")  # Expected: (1, 11)
print(f"Probabilities sum: {predictions.sum():.2f}")  # Expected: ~1.0
print("✅ Test 1.1 PASSED")
```

**Expected Output:**
```
✅ Model loaded successfully!
Input shape: (None, 224, 224, 3)
Output shape: (None, 11)
Predictions shape: (1, 11)
Probabilities sum: 1.00
✅ Test 1.1 PASSED
```

---

### Test 1.2: ML Engine Service

**Goal:** Use ML engine service (backend integration layer)

```python
from services.ml_engine import MLEngine

# Initialize ML engine
engine = MLEngine()

print(f"✅ ML engine initialized")
print(f"Model loaded: {engine._model is not None}")

# Create test image (green leaf)
from PIL import Image
from io import BytesIO

test_image = Image.new('RGB', (224, 224), color=(34, 139, 34))  # Green
img_bytes = BytesIO()
test_image.save(img_bytes, format='JPEG')
image_data = img_bytes.getvalue()

# Predict
result = engine.predict(image_data)

print("\n📊 Prediction Result:")
print(f"  Deficiency: {result['deficiency']}")
print(f"  Confidence: {result['confidence']:.2%}")
print(f"  Conclusive: {result['is_conclusive']}")
print(f"  Processing time: {result['processing_time_ms']:.0f} ms")

print("\n✅ Test 1.2 PASSED")
```

**Expected Output:**
```
✅ ML engine initialized
Model loaded: True

📊 Prediction Result:
  Deficiency: Healthy
  Confidence: 95%
  Conclusive: True
  Processing time: 850 ms

✅ Test 1.2 PASSED
```

---

### Test 1.3: Convenience Function

**Goal:** Use simple convenience function

```python
from services.ml_engine import predict_deficiency

# Load test image
with open('../ml/test_images/healthy_leaf.jpg', 'rb') as f:
    image_data = f.read()

# Predict (one line!)
result = predict_deficiency(image_data)

print("📊 Prediction Result:")
print(f"  Deficiency: {result['deficiency']}")
print(f"  Confidence: {result['confidence']:.2%}")
print(f"  All predictions:")
for deficiency, prob in sorted(result['all_predictions'].items(), 
                                key=lambda x: x[1], reverse=True)[:3]:
    print(f"    {deficiency}: {prob:.2%}")

print("\n✅ Test 1.3 PASSED")
```

---

## Part 2: API Endpoint Testing

### Test 2.1: Start Backend Server

```bash
# Start backend (separate terminal)
cd backend
source venv/bin/activate  # Linux/Mac
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

---

### Test 2.2: Health Check Endpoint

**Goal:** Verify ML health endpoint works

```bash
# New terminal
curl http://localhost:8000/api/ml/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_version": "1.0",
  "uptime_seconds": 45
}
```

**✅ Test 2.2 PASSED** if status is "healthy"

---

### Test 2.3: Model Info Endpoint

**Goal:** Retrieve model metadata

```bash
curl http://localhost:8000/api/ml/info
```

**Expected Response:**
```json
{
  "model_name": "NutriPlot Nutrient Deficiency Classifier",
  "version": "1.0",
  "classes": [
    "Healthy",
    "Nitrogen Deficiency",
    "Potassium Deficiency",
    ...
  ],
  "confidence_threshold": 0.7,
  "input_size": [224, 224],
  "model_size_mb": 11.5
}
```

**✅ Test 2.3 PASSED** if model info returned

---

### Test 2.4: Prediction Endpoint (Valid Image)

**Goal:** Make prediction via API

```bash
# Download test image (or use your own)
curl -o test_leaf.jpg https://via.placeholder.com/500/228B22/FFFFFF?text=Healthy+Leaf

# Make prediction
curl -X POST http://localhost:8000/api/ml/predict \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@test_leaf.jpg"
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "deficiency": "Nitrogen Deficiency",
    "confidence": 0.87,
    "is_conclusive": true,
    "all_predictions": {
      "Healthy": 0.045,
      "Nitrogen Deficiency": 0.872,
      "Potassium Deficiency": 0.083,
      ...
    },
    "processing_time_ms": 847,
    "model_version": "1.0"
  }
}
```

**✅ Test 2.4 PASSED** if prediction returned successfully

---

### Test 2.5: Error Handling (Invalid Image)

**Goal:** Verify error handling works

```bash
# Test with non-image file
echo "not an image" > invalid.txt
curl -X POST http://localhost:8000/api/ml/predict \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@invalid.txt"
```

**Expected Response:**
```json
{
  "error": "Image file is corrupted or invalid format",
  "status_code": 400
}
```

**✅ Test 2.5 PASSED** if error is returned with 400 status

---

### Test 2.6: Low Confidence Handling

**Goal:** Verify low-confidence prediction flagging

```python
# Create ambiguous image (gray, mid-tone)
from PIL import Image
from io import BytesIO

ambiguous_image = Image.new('RGB', (224, 224), color=(128, 128, 128))
img_bytes = BytesIO()
ambiguous_image.save(img_bytes, format='JPEG')

# Save to file
with open('ambiguous.jpg', 'wb') as f:
    f.write(img_bytes.getvalue())
```

```bash
curl -X POST http://localhost:8000/api/ml/predict \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@ambiguous.jpg"
```

**Expected Response:**
```json
{
  "success": true,
  "data": {
    "deficiency": "...",
    "confidence": 0.62,
    "is_conclusive": false,
    "warning": "Low confidence prediction. Manual review recommended.",
    ...
  }
}
```

**✅ Test 2.6 PASSED** if `is_conclusive` is `false` and warning present

---

## Part 3: Integration Testing

### Test 3.1: End-to-End Workflow

**Goal:** Complete user workflow (upload → predict → database → response)

**Step 1: Create user account**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123",
    "username": "testuser"
  }'
```

**Step 2: Login**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123"
  }'
```

Save the returned token:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Step 3: Make prediction**
```bash
TOKEN="<paste token here>"

curl -X POST http://localhost:8000/api/ml/predict \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@test_leaf.jpg"
```

**Step 4: Verify in database**
```bash
psql -h localhost -U nutriplot_user -d nutriplot_db

-- Check prediction saved
SELECT id, deficiency, confidence, is_conclusive, created_at 
FROM predictions 
ORDER BY created_at DESC 
LIMIT 1;
```

**Expected:**
```
 id |     deficiency       | confidence | is_conclusive |         created_at
----+----------------------+------------+---------------+----------------------------
  1 | Nitrogen Deficiency  |       0.87 |             t | 2026-02-15 14:30:00.123456
```

**✅ Test 3.1 PASSED** if prediction saved to database

---

### Test 3.2: Concurrent Predictions

**Goal:** Test multiple simultaneous predictions (thread safety)

```bash
# Install Apache Bench (if not installed)
# Ubuntu: sudo apt-get install apache2-utils
# Mac: brew install ab

# Run 10 concurrent requests
ab -n 10 -c 5 \
  -H "Authorization: Bearer $TOKEN" \
  -p test_leaf.jpg \
  -T "multipart/form-data" \
  http://localhost:8000/api/ml/predict
```

**Expected Output:**
```
Concurrency Level:      5
Time taken for tests:   2.5 seconds
Complete requests:      10
Failed requests:        0
```

**✅ Test 3.2 PASSED** if all requests succeed (Failed requests: 0)

---

### Test 3.3: Performance Benchmark

**Goal:** Verify inference speed meets targets (<2s)

```python
import time
import statistics

# Load test image
with open('test_leaf.jpg', 'rb') as f:
    image_data = f.read()

# Run 10 predictions
times = []
for i in range(10):
    start = time.time()
    result = predict_deficiency(image_data)
    duration = time.time() - start
    times.append(duration * 1000)  # Convert to ms
    print(f"Prediction {i+1}: {duration*1000:.0f} ms")

# Statistics
print(f"\nAverage: {statistics.mean(times):.0f} ms")
print(f"Median: {statistics.median(times):.0f} ms")
print(f"Min: {min(times):.0f} ms")
print(f"Max: {max(times):.0f} ms")

# Check target
avg = statistics.mean(times)
if avg < 2000:
    print(f"\n✅ Test 3.3 PASSED (avg {avg:.0f} ms < 2000 ms target)")
else:
    print(f"\n❌ Test 3.3 FAILED (avg {avg:.0f} ms > 2000 ms target)")
```

**Expected Output:**
```
Prediction 1: 847 ms
Prediction 2: 52 ms
Prediction 3: 48 ms
...

Average: 150 ms
Median: 50 ms
Min: 47 ms
Max: 847 ms

✅ Test 3.3 PASSED (avg 150 ms < 2000 ms target)
```

---

## Part 4: Debugging & Monitoring

### Test 4.1: Log Analysis

**Goal:** Read and understand ML logs

```bash
# View recent ML logs
tail -n 50 logs/ml_predictions.log
```

**Expected Log Entries:**
```json
{"timestamp": "2026-02-15T14:30:00.123Z", "level": "INFO", "event": "prediction_success", "deficiency": "Nitrogen Deficiency", "confidence": 0.872, "processing_time_ms": 847}
{"timestamp": "2026-02-15T14:30:05.456Z", "level": "INFO", "event": "prediction_success", "deficiency": "Healthy", "confidence": 0.95, "processing_time_ms": 52}
```

**Analysis:**
- ✅ Predictions logging successfully
- ✅ Processing times reasonable (~50ms after first)
- ✅ Confidence scores appropriate

**✅ Test 4.1 PASSED** if logs look correct

---

### Test 4.2: Error Identification

**Goal:** Trigger and identify error

```bash
# Trigger error (non-existent model)
mv models/nutriplot_model.h5 models/nutriplot_model.h5.backup

# Restart backend
# (Should fail or show error)

# Check logs
tail -n 20 logs/backend.log | grep -i error
```

**Expected Error:**
```
ERROR: Model file not found at ./models/nutriplot_model.h5
```

**Fix:**
```bash
mv models/nutriplot_model.h5.backup models/nutriplot_model.h5
# Restart backend
```

**✅ Test 4.2 PASSED** if error identified and fixed

---

### Test 4.3: Performance Monitoring

**Goal:** Use monitoring endpoint

```bash
# Make 20 predictions first
for i in {1..20}; do
  curl -X POST http://localhost:8000/api/ml/predict \
    -H "Authorization: Bearer $TOKEN" \
    -F "file=@test_leaf.jpg" \
    > /dev/null 2>&1
done

# Check performance stats
curl http://localhost:8000/api/ml/performance
```

**Expected Response:**
```json
{
  "avg_preprocess_ms": 52.3,
  "avg_inference_ms": 48.7,
  "avg_total_ms": 101.0,
  "count": 20
}
```

**✅ Test 4.3 PASSED** if stats look reasonable

---

## Part 5: Deployment Verification

### Test 5.1: Environment Variables

**Goal:** Verify all needed environment variables

```bash
# Check environment
python -c "
import os
required = ['DATABASE_URL', 'SECRET_KEY', 'MODEL_PATH']
missing = [var for var in required if not os.getenv(var)]

if missing:
    print(f'❌ Missing: {missing}')
else:
    print('✅ All environment variables set')
"
```

---

### Test 5.2: Docker Deployment (Optional)

**Goal:** Verify model works in Docker

```dockerfile
# Dockerfile (if not exists)
FROM python:3.9

WORKDIR /app

# Copy model
COPY models/nutriplot_model.h5 /app/models/

# Copy backend
COPY . /app/

# Install dependencies
RUN pip install -r requirements.txt

# Expose port
EXPOSE 8000

# Start server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# Build image
docker build -t nutriplot-backend .

# Run container
docker run -d -p 8000:8000 --name nutriplot nutriplot-backend

# Test
curl http://localhost:8000/api/ml/health

# Check logs
docker logs nutriplot

# Clean up
docker stop nutriplot
docker rm nutriplot
```

**✅ Test 5.2 PASSED** if Docker container works

---

## Part 6: Handover Checklist

### Backend Team Independence Verification

**The backend team should be able to:**

- [ ] **Start backend server independently**
  ```bash
  cd backend
  source venv/bin/activate
  uvicorn main:app --reload
  ```

- [ ] **Run ML predictions via API**
  ```bash
  curl -X POST http://localhost:8000/api/ml/predict -F "file=@image.jpg"
  ```

- [ ] **Check ML model health**
  ```bash
  curl http://localhost:8000/api/ml/health
  ```

- [ ] **Read and understand ML logs**
  ```bash
  tail -f logs/ml_predictions.log
  ```

- [ ] **Identify common errors**
  - Model not found → Copy model file
  - TensorFlow not installed → `pip install tensorflow`
  - Corrupted image → Return 400 error

- [ ] **Monitor ML performance**
  ```bash
  curl http://localhost:8000/api/ml/performance
  ```

- [ ] **Update model file**
  ```bash
  # Replace model
  cp new_model.h5 models/nutriplot_model.h5
  # Restart backend
  ```

- [ ] **Run ML tests**
  ```bash
  pytest ml/tests/ -m integration
  ```

- [ ] **Debug predictions**
  - Use troubleshooting guide
  - Check logs
  - Verify image format
  - Test with known-good image

- [ ] **Deploy to production**
  - Docker or manual deployment
  - Environment variables set
  - Model file included
  - TensorFlow installed

---

## Troubleshooting Common Issues

### Issue: "Module not found: tensorflow"

```bash
pip install tensorflow>=2.15.0
python -c "import tensorflow as tf; print(tf.__version__)"
```

### Issue: "Model file not found"

```bash
cp ../ml/models/nutriplot_model_v1.h5 models/nutriplot_model.h5
ls -lh models/nutriplot_model.h5
```

### Issue: "Prediction timeout"

Check image size:
```bash
ls -lh test_image.jpg
# If >5 MB, resize before upload
```

### Issue: Backend won't start

Check logs:
```bash
tail -n 50 logs/backend.log
```

Check port:
```bash
lsof -i :8000  # Linux/Mac
netstat -ano | findstr :8000  # Windows
```

---

## Success Criteria

### ✅ Verification Complete When:

1. **All Part 1 tests pass** (Standalone ML)
2. **All Part 2 tests pass** (API endpoints)
3. **All Part 3 tests pass** (Integration)
4. **All Part 4 tests pass** (Debugging)
5. **All Part 5 tests pass** (Deployment)
6. **All Part 6 checkboxes checked** (Independence)

### 📊 Expected Results:

| Test Area | Tests | Pass Criteria |
|-----------|-------|---------------|
| **Standalone ML** | 3 | All pass, model loads, predictions work |
| **API Endpoints** | 6 | All endpoints respond correctly |
| **Integration** | 3 | End-to-end workflow complete |
| **Debugging** | 3 | Logs understood, errors identified |
| **Deployment** | 2 | Environment verified, Docker works |
| **Independence** | 10 | Backend team can operate independently |

---

## Next Steps After Verification

1. **Review documentation:**
   - [ML README](../ml/README.md)
   - [Troubleshooting Guide](TROUBLESHOOTING.md)
   - [Team Presentation](TEAM_PRESENTATION.md)
   - [Architecture Decisions](ARCHITECTURE_DECISIONS.md)

2. **Practice scenarios:**
   - Model update deployment
   - Error investigation
   - Performance optimization
   - Log analysis

3. **Set up monitoring:**
   - Grafana dashboards (optional)
   - Log aggregation (ELK stack, optional)
   - Alert thresholds

4. **Establish maintenance cadence:**
   - Monthly monitoring (Phase 17)
   - Quarterly retraining (Phase 17)
   - Performance review

---

## Feedback & Questions

**After completing verification, please provide feedback:**

- What worked well?
- What was confusing?
- What additional documentation is needed?
- Are you confident running ML independently?

**Contact ML Team:**
- Slack: #ml-team
- Email: ml-team@nutriplot.ai
- Office Hours: Tuesdays 2-4 PM

---

**Verification Complete! 🎉**

The backend team is now empowered to:
- ✅ Run ML predictions independently
- ✅ Debug common ML issues
- ✅ Monitor ML performance
- ✅ Deploy ML updates
- ✅ Maintain the ML system

**Thank you for completing the handover!**

---

**Version:** 1.0  
**Last Updated:** February 15, 2026  
**Document Owner:** ML Engineering Team
