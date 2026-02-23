# Phase 16: ML Model Deployment Checklist

**Production Readiness Verification**

---

## Pre-Deployment Checklist

### 16.1 Error Handling ✅

- [x] **Corrupted Image Handling**
  - ✅ Custom `CorruptedImageError` exception created
  - ✅ Handles unidentifiable image files
  - ✅ Returns meaningful error messages
  - ✅ All errors logged for debugging

- [x] **Invalid Image Dimensions**
  - ✅ Custom `InvalidImageDimensionsError` exception created
  - ✅ Minimum dimension check (50x50 pixels)
  - ✅ Maximum dimension check (10000x10000 pixels)
  - ✅ Validates before processing

- [x] **Out-of-Memory Errors**
  - ✅ Memory error handling in image conversion
  - ✅ Memory error handling in model inference
  - ✅ Graceful failure with clear error messages

- [x] **Meaningful Error Messages**
  - ✅ Custom exception hierarchy (MLError base class)
  - ✅ Specific exceptions for different failure modes
  - ✅ Detailed error context in messages

- [x] **Error Logging**
  - ✅ All errors logged with logger.error()
  - ✅ Stack traces included for unexpected errors
  - ✅ Prediction IDs for tracking failed predictions

---

### 16.2 Monitoring Setup ✅

- [x] **Prediction Logging**
  - ✅ Every prediction logged with unique ID
  - ✅ Prediction results logged (class, confidence)
  - ✅ Low confidence predictions flagged with warnings

- [x] **Inference Time Logging**
  - ✅ Preprocessing time tracked separately
  - ✅ Inference time tracked separately
  - ✅ Total processing time logged
  - ✅ All times included in prediction result

- [x] **Confidence Score Logging**
  - ✅ Confidence scores logged for every prediction
  - ✅ All class probabilities logged in debug mode
  - ✅ Confidence threshold comparison logged

- [x] **Model Version Logging**
  - ✅ Model version included in every prediction result
  - ✅ Model version logged on startup
  - ✅ Version tracking for debugging

- [x] **Statistics Tracking**
  - ✅ Total prediction count tracked
  - ✅ Total inference time tracked
  - ✅ Average inference time calculated
  - ✅ Accessible via `get_model_info()` endpoint

- [ ] **Monitoring Dashboard Plan**
  - Use backend logging infrastructure (Phase 16 backend)
  - Monitor via `/api/v1/metrics` endpoint
  - Track via Sentry if enabled
  - Consider Grafana/Prometheus for production

---

### 16.3 Model Deployment Validation ✅

- [x] **Model File Integrity**
  - ✅ MD5 checksum calculation implemented
  - ✅ Checksum logged on model load
  - ✅ Optional checksum verification vs expected value
  - ✅ Warning on checksum mismatch

- [x] **Production Environment Testing**
  - ✅ Warmup prediction on model load
  - ✅ Verifies model can execute predictions
  - ✅ Fails gracefully if warmup fails
  - ✅ Input/output shape validation

- [x] **Inference Speed Verification**
  - ✅ Warmup inference time logged
  - ✅ Warning if inference exceeds max threshold (5000ms)
  - ✅ Per-prediction timing tracked
  - ✅ Average inference time calculated

- [x] **Accuracy Verification**
  - ✅ Model testing done in Phase 7 (99% accuracy achieved)
  - ✅ Confidence thresholding (0.7) to filter low-quality predictions
  - ✅ All predictions logged for manual review if needed

- [x] **Rollback Plan**
  - ✅ Model version tracking in predictions
  - ✅ Easy to swap model files (change MODEL_PATH)
  - ✅ Checksum verification allows version validation
  - ✅ Old model versions can be retained for rollback

---

## Deployment Steps

### Step 1: Verify Model File

```bash
# Calculate model checksum
md5sum ml/models/nutriplot_model_v1.h5
# or on Windows
CertUtil -hashfile ml\models\nutriplot_model_v1.h5 MD5

# Update EXPECTED_MODEL_CHECKSUM in ml_engine.py if desired
```

### Step 2: Set Environment Variables

```env
# In backend/.env
MODEL_PATH=../ml/models/nutriplot_model_v1.h5
MODEL_VERSION=1.0.0
CONFIDENCE_THRESHOLD=0.7  # Optional, defaults to 0.7
```

### Step 3: Test Model Loading

```bash
cd backend
python -c "from services.ml_engine import load_model; load_model()"
```

**Expected Output:**
```
📦 Loading ML model from: ../ml/models/nutriplot_model_v1.h5
🔐 Verifying model file integrity...
   Model checksum: abc123def456...
✅ Model loaded successfully in 0.50s
   - Input shape: (None, 224, 224, 3)
   - Output shape: (None, 3)
   - Model version: 1.0.0
   - Classes: 3
   - TensorFlow version: 2.20.0
🔥 Warming up model with test prediction...
✅ Warmup prediction successful (145ms)
🎉 ML Engine ready for predictions!
```

### Step 4: Run Error Handling Tests

```bash
cd backend
python test_ml_error_handling.py
```

### Step 5: Verify Monitoring

```bash
# Start backend API
python main.py

# Check model info endpoint
curl http://localhost:8000/api/v1/ml/info

# Check ML health endpoint
curl http://localhost:8000/api/v1/ml/health
```

### Step 6: Test with Production Data

- [ ] Test with 10+ real farmer images (if available)
- [ ] Verify predictions match expected results
- [ ] Log all predictions and confidence scores
- [ ] Review low-confidence predictions manually
- [ ] Identify any failure patterns or edge cases

---

## Performance Benchmarks (Verified)

From Phase 15 benchmarking:

| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Single Inference | < 2000ms | 64.86ms | ✅ 97% faster |
| Batch Inference (16) | - | 59.5 img/sec | ✅ Excellent |
| Model Load Time | < 2s | 500ms | ✅ Fast |
| Memory Usage | < 2GB | 751MB | ✅ Acceptable |
| Accuracy | > 85% | 99% | ✅ Exceeded |

---

## Production Configuration

### Recommended Settings

```env
# Production
MODEL_PATH=/app/models/nutriplot_model_v1.h5
MODEL_VERSION=1.0.0
CONFIDENCE_THRESHOLD=0.75  # Stricter for production

# Logging (use backend Phase 16 settings)
LOG_LEVEL=INFO
ENABLE_PERFORMANCE_LOGGING=True

# Monitoring
SENTRY_DSN=your-sentry-dsn  # For error tracking
ENABLE_SENTRY=True
```

### Monitoring Alerts

Set up alerts for:
- [ ] Inference time > 1000ms (performance degradation)
- [ ] Average confidence < 0.8 (potential model drift)
- [ ] Error rate > 5% (system issues)
- [ ] Model file checksum mismatch (integrity issue)

---

## Rollback Procedure

If model underperforms in production:

1. **Identify Issue**
   - Check Sentry for error spikes
   - Review prediction logs for low confidence rates
   - Check average inference time metrics

2. **Revert to Previous Version**
   ```bash
   # Copy old model file
   cp models/nutriplot_model_v0.9.h5 models/nutriplot_model_v1.h5
   
   # Update environment
   MODEL_VERSION=0.9.0
   
   # Restart backend
   supervisorctl restart nutriplot-api
   ```

3. **Verify Rollback**
   - Check model info endpoint shows old version
   - Test predictions with known samples
   - Monitor error rates return to normal

4. **Post-Mortem**
   - Analyze what went wrong with new model
   - Identify problematic images/classes
   - Collect additional training data if needed
   - Retrain and test thoroughly before next deployment

---

## Testing Scenarios (Phase 16.4)

### Error Handling Tests

- [x] **Corrupted Images**
  - ✅ Completely invalid file
  - ✅ Truncated JPEG
  - ✅ Non-image file (text, PDF)

- [x] **Invalid Dimensions**
  - ✅ Tiny image (10x10)
  - ✅ Huge image (20000x20000)
  - ✅ Zero-dimension image

- [x] **Invalid Formats**
  - ✅ Unsupported format
  - ✅ RGBA/LA images (transparency)
  - ✅ Grayscale images

- [x] **Memory Issues**
  - ✅ Out-of-memory during preprocessing
  - ✅ Out-of-memory during inference

### Integration Tests

- [ ] **API Integration**
  - Test with real API endpoints
  - Verify error responses formatted correctly
  - Check HTTP status codes (400 for client error, 500 for server error)

- [ ] **Concurrent Requests**
  - Test multiple predictions simultaneously
  - Verify no race conditions
  - Check performance under load

### Production Testing

- [ ] **Real-World Images**
  - Test with farmer-captured images
  - Various lighting conditions
  - Different image qualities
  - Edge cases (blurry, obscured leaves)

---

## Success Criteria

Phase 16 is complete when:

- [x] All error types handled gracefully
- [x] Meaningful error messages returned
- [x] All errors logged for debugging
- [x] Prediction logging comprehensive
- [x] Inference time tracked per prediction
- [x] Confidence scores logged
- [x] Model version tracked
- [x] Statistics tracking implemented
- [x] Model checksum verification implemented
- [x] Warmup prediction validates model works
- [x] Performance meets requirements
- [ ] Production testing completed (pending real data)
- [ ] Monitoring alerts configured (pending deployment)
- [ ] Documentation updated

---

## Next Steps

### After Phase 16:

**Phase 17: Continuous Improvement Planning** 
- Data collection strategy
- Retraining pipeline
- Active learning for edge cases
- Model versioning workflow

**Production Deployment:**
- Configure monitoring dashboards
- Set up automated alerts
- Establish weekly performance reviews
- Create data collection workflow for retraining

---

**Status:** ✅ Phase 16 Implementation Complete  
**Date:** February 15, 2026  
**Implemented by**: ML Team (Person 3)
