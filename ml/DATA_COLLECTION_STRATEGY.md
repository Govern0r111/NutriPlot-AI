# Data Collection Strategy - Phase 17.1

**Purpose:** Define how production data will be collected, stored, and used to improve the NutriPlot AI model over time.

**Date:** February 15, 2026  
**Model Version:** v1 (99% test accuracy)

---

## 1. Production Prediction Logging

### 1.1 What to Collect

For every prediction made in production, collect:

**Required Fields:**
- `prediction_id` - Unique identifier (MD5 hash - already implemented)
- `timestamp` - When prediction was made
- `image_hash` - Hash of input image (for deduplication)
- `predicted_class` - Model's prediction
- `confidence_score` - Prediction confidence (0-1)
- `all_class_probabilities` - Full probability distribution
- `model_version` - Version of model used
- `inference_time_ms` - Processing time
- `image_metadata` - Width, height, format, file size

**Optional Fields:**
- `user_id` - Anonymous user identifier (if available)
- `location` - Geographic location (if available and consented)
- `crop_type` - Type of crop (if provided by user)
- `timestamp_captured` - When photo was taken (from EXIF)

### 1.2 Storage Schema

**Database Table: `production_predictions`**

```sql
CREATE TABLE production_predictions (
    id SERIAL PRIMARY KEY,
    prediction_id VARCHAR(64) UNIQUE NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    image_hash VARCHAR(64) NOT NULL,
    predicted_class VARCHAR(50) NOT NULL,
    confidence_score FLOAT NOT NULL,
    all_class_probabilities JSONB NOT NULL,
    model_version VARCHAR(20) NOT NULL,
    inference_time_ms FLOAT NOT NULL,
    image_width INTEGER,
    image_height INTEGER,
    image_format VARCHAR(10),
    image_size_bytes INTEGER,
    user_id VARCHAR(64),
    location GEOGRAPHY(POINT),
    crop_type VARCHAR(50),
    timestamp_captured TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for common queries
CREATE INDEX idx_predictions_timestamp ON production_predictions(timestamp DESC);
CREATE INDEX idx_predictions_confidence ON production_predictions(confidence_score);
CREATE INDEX idx_predictions_model_version ON production_predictions(model_version);
CREATE INDEX idx_predictions_predicted_class ON production_predictions(predicted_class);
```

### 1.3 Implementation

**Location:** `backend/services/ml_engine.py` (already has prediction_id and logging)

**Enhancement needed:**
```python
# Add to predict() method after getting prediction
from services.data_collector import log_production_prediction

log_production_prediction(
    prediction_id=prediction_id,
    image_hash=hashlib.md5(image_bytes).hexdigest(),
    predicted_class=predicted_class,
    confidence_score=confidence,
    all_probabilities=all_predictions,
    model_version=self.model_version,
    inference_time_ms=processing_time,
    image_metadata={
        'width': original_width,
        'height': original_height,
        'format': image_format,
        'size_bytes': len(image_bytes)
    }
)
```

---

## 2. User Feedback Collection

### 2.1 Feedback Types

**Binary Feedback:**
- ✅ "This prediction was correct"
- ❌ "This prediction was incorrect"

**Detailed Feedback:**
- Correct class selection (if prediction wrong)
- Confidence rating (1-5 stars)
- Optional text comment

### 2.2 Feedback UI Design

**Display after prediction:**
```
┌─────────────────────────────────────────┐
│ Prediction: Nitrogen Deficiency (85%)   │
│                                         │
│ Was this prediction helpful?           │
│ [ 👍 Yes ]  [ 👎 No ]                   │
│                                         │
│ If incorrect, what deficiency is it?   │
│ [ Dropdown: All deficiency types ]     │
│                                         │
│ [ Submit Feedback ]                     │
└─────────────────────────────────────────┘
```

### 2.3 Feedback Storage

**Database Table: `prediction_feedback`**

```sql
CREATE TABLE prediction_feedback (
    id SERIAL PRIMARY KEY,
    prediction_id VARCHAR(64) NOT NULL REFERENCES production_predictions(prediction_id),
    feedback_type VARCHAR(20) NOT NULL, -- 'correct', 'incorrect', 'rating'
    is_correct BOOLEAN,
    correct_class VARCHAR(50), -- If user provided correction
    confidence_rating INTEGER, -- 1-5 stars
    user_comment TEXT,
    user_id VARCHAR(64),
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_feedback_prediction_id ON prediction_feedback(prediction_id);
CREATE INDEX idx_feedback_is_correct ON prediction_feedback(is_correct);
CREATE INDEX idx_feedback_timestamp ON prediction_feedback(timestamp DESC);
```

### 2.4 API Endpoint

**Endpoint:** `POST /api/ml/feedback`

**Request Body:**
```json
{
  "prediction_id": "abc123...",
  "is_correct": false,
  "correct_class": "Phosphorus Deficiency",
  "confidence_rating": 3,
  "user_comment": "Leaves were more purple than shown in example"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Thank you for your feedback!"
}
```

---

## 3. Data Annotation Workflow

### 3.1 Identifying Images for Annotation

**Priority Queue:**
1. **High Priority:** Low confidence predictions (< 70%)
2. **Medium Priority:** User-corrected predictions
3. **Low Priority:** Random sampling of high-confidence predictions

**Weekly Target:** Annotate 100-200 new images

### 3.2 Annotation Tools

**Option 1: Labelbox / Label Studio (Recommended)**
- Free tier available
- Easy to set up
- Export to common formats
- Multi-annotator support

**Option 2: Custom Annotation Tool**
- Build simple web interface
- Show image + prediction
- Allow expert to confirm/correct
- Track annotator agreement

### 3.3 Annotation Quality Control

**Process:**
1. Each image annotated by 2 independent experts
2. If disagreement, third expert breaks tie
3. Track inter-annotator agreement (target: >90%)
4. Regular calibration meetings with annotators

**Annotator Guidelines:**
- Reference images for each deficiency type
- Decision tree for ambiguous cases
- Severity thresholds (if implementing severity detection)

### 3.4 Annotation Storage

**Database Table: `annotated_images`**

```sql
CREATE TABLE annotated_images (
    id SERIAL PRIMARY KEY,
    image_hash VARCHAR(64) UNIQUE NOT NULL,
    prediction_id VARCHAR(64) REFERENCES production_predictions(prediction_id),
    ground_truth_class VARCHAR(50) NOT NULL,
    confidence_level VARCHAR(20), -- 'certain', 'probable', 'uncertain'
    annotator_id VARCHAR(64) NOT NULL,
    annotation_timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    verified_by VARCHAR(64), -- Second annotator
    verification_timestamp TIMESTAMP WITH TIME ZONE,
    annotation_notes TEXT,
    quality_score FLOAT, -- Inter-annotator agreement
    included_in_training BOOLEAN DEFAULT FALSE,
    training_split VARCHAR(10) -- 'train', 'valid', 'test'
);

CREATE INDEX idx_annotated_ground_truth ON annotated_images(ground_truth_class);
CREATE INDEX idx_annotated_included ON annotated_images(included_in_training);
```

---

## 4. Data Storage for Retraining

### 4.1 Image Storage

**Storage Service:** AWS S3 / Google Cloud Storage / Azure Blob Storage

**Folder Structure:**
```
nutriplot-production-data/
├── raw/
│   ├── 2026-02/
│   │   ├── {image_hash}.jpg
│   │   └── ...
│   └── 2026-03/
├── annotated/
│   ├── nitrogen_deficiency/
│   ├── phosphorus_deficiency/
│   ├── potassium_deficiency/
│   └── ...
└── retraining-datasets/
    ├── v2_dataset_2026-03/
    │   ├── train/
    │   ├── valid/
    │   └── test/
    └── ...
```

**Retention Policy:**
- Raw images: Keep for 2 years
- Annotated images: Keep indefinitely
- Duplicate images: Remove after 30 days

### 4.2 Privacy and Compliance

**GDPR/Privacy Considerations:**
- ✅ Anonymous data collection (no PII)
- ✅ Optional user consent for data improvement
- ✅ Right to delete: Hash-based deletion mechanism
- ✅ Data minimization: Only collect what's needed
- ✅ Transparent data usage policy

**Consent Banner:**
```
"Help improve NutriPlot AI! Your anonymized predictions may be 
used to improve our model. Images never contain personal information. 
[Learn More] [Opt Out]"
```

### 4.3 Data Export Format

**For Retraining:**
```json
{
  "dataset_version": "v2",
  "created_date": "2026-03-15",
  "total_images": 15420,
  "class_distribution": {
    "Nitrogen Deficiency": 3240,
    "Phosphorus Deficiency": 2890,
    "Potassium Deficiency": 3120,
    ...
  },
  "train_split": 0.7,
  "valid_split": 0.15,
  "test_split": 0.15,
  "images": [
    {
      "image_path": "s3://nutriplot-data/annotated/nitrogen/img_001.jpg",
      "class": "Nitrogen Deficiency",
      "hash": "abc123...",
      "source": "production",
      "annotation_quality": 0.95,
      "split": "train"
    },
    ...
  ]
}
```

---

## 5. Monitoring and Analytics

### 5.1 Daily Metrics Dashboard

**Key Metrics:**
- Total predictions per day
- Average confidence score
- Confidence distribution by class
- Low confidence predictions (< 70%)
- User feedback rate
- Correction rate (% predictions corrected by users)

### 5.2 Data Quality Metrics

**Track Weekly:**
- New annotated images added
- Inter-annotator agreement rate
- Data imbalance ratio (most common / least common class)
- Duplicate detection rate

### 5.3 Trigger Conditions for Retraining

**Automatic Triggers:**
1. **Data Volume:** 5,000+ new annotated images
2. **Performance Drop:** Correction rate > 15% for 2+ weeks
3. **Time-based:** 3 months since last retraining
4. **Class Imbalance:** New data significantly improves minority classes

**Manual Triggers:**
- Major crop disease outbreak (new patterns)
- User feedback indicates systematic errors
- New deficiency types to add

---

## 6. Implementation Roadmap

### Phase 1: Basic Logging (Week 1-2)
- ✅ Prediction logging already implemented in ml_engine.py
- [ ] Create database tables
- [ ] Implement async logging to avoid slowing down API
- [ ] Set up basic monitoring dashboard

### Phase 2: Feedback Collection (Week 3-4)
- [ ] Add feedback API endpoint
- [ ] Integrate feedback UI in frontend
- [ ] Connect feedback to prediction_id
- [ ] Track feedback metrics

### Phase 3: Annotation Workflow (Week 5-6)
- [ ] Set up annotation tool (Label Studio)
- [ ] Create annotation guidelines document
- [ ] Recruit/train annotators
- [ ] Start weekly annotation sprints

### Phase 4: Storage & Export (Week 7-8)
- [ ] Set up cloud storage (S3/GCS)
- [ ] Implement image upload/retrieval
- [ ] Create data export script for retraining
- [ ] Test privacy/GDPR compliance

---

## 7. Cost Estimation

**Storage Costs (per month):**
- Database storage: $10-20 (PostgreSQL)
- Image storage (S3): $0.023/GB → ~$5-10 for 5,000 images
- Data transfer: $5-15

**Annotation Costs:**
- Manual annotation: $0.10-0.50 per image
- 200 images/week × 4 weeks = 800 images/month
- Monthly cost: $80-400

**Total Estimated Monthly Cost:** $100-450

---

## 8. Success Criteria

**After 3 Months:**
- ✅ 10,000+ production predictions logged
- ✅ 5% user feedback rate
- ✅ 2,000+ newly annotated images
- ✅ <5% data loss/corruption rate
- ✅ Privacy compliance verified

**After 6 Months:**
- ✅ Ready for first model retraining (v2)
- ✅ Annotation quality >90% agreement
- ✅ Balanced dataset across all deficiency types
- ✅ Active learning pipeline operational
