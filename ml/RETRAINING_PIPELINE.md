# Model Retraining Pipeline - Phase 17.2

**Purpose:** Document the complete process for retraining the NutriPlot AI model with new production data.

**Date:** February 15, 2026  
**Current Model Version:** v1 (99% test accuracy)  
**Next Expected Retraining:** May 2026

---

## 1. Retraining Triggers

### 1.1 Automatic Triggers

**Data Volume Threshold:**
- **Trigger:** 5,000+ new annotated images collected
- **Why:** Sufficient data to meaningfully improve model
- **Check Frequency:** Weekly automated check

**Performance Degradation:**
- **Trigger:** User correction rate > 15% for 2+ consecutive weeks
- **Why:** Indicates model performance declining in production
- **Check Frequency:** Daily monitoring, weekly trend analysis

**Time-Based:**
- **Trigger:** 3 months since last retraining
- **Why:** Regular updates even if metrics stable
- **Check Frequency:** Calendar-based reminder

**Class Imbalance Improvement:**
- **Trigger:** New data improves minority class representation by >20%
- **Why:** Chance to address previous imbalances
- **Check Frequency:** Weekly class distribution analysis

### 1.2 Manual Triggers

**Critical Issues:**
- Systematic misclassification pattern discovered
- New deficiency type needs to be added
- Major crop disease outbreak with new visual patterns
- User feedback indicates specific weakness

**Process:** ML team member creates retraining ticket with justification

---

## 2. Retraining Decision Framework

### 2.1 Pre-Retraining Checklist

Before initiating retraining, verify:

- [ ] **Data Quality:** Inter-annotator agreement >90%
- [ ] **Data Quantity:** Minimum 5,000 new images OR critical issue identified
- [ ] **Data Balance:** No class has <10% representation
- [ ] **Annotation Complete:** All selected images have verified labels
- [ ] **Infrastructure Ready:** GPU resources available (Google Colab T4)
- [ ] **Team Availability:** ML engineer available for 1-2 days
- [ ] **Approval:** Stakeholder sign-off if major changes

### 2.2 Cost-Benefit Analysis

**Costs:**
- Engineering time: 8-16 hours
- Compute resources: $5-10 (Google Colab Pro if needed)
- Deployment time: 2-4 hours
- Risk of regression: Low (A/B testing mitigates)

**Benefits:**
- Improved accuracy on new patterns
- Better handling of edge cases
- Updated to reflect current crop conditions
- Increased user trust

**Decision:** Proceed if benefits outweigh costs (usually yes if triggered)

---

## 3. Data Preparation

### 3.1 Data Export from Production

**Script:** `ml/scripts/export_training_data.py`

```python
"""
Export annotated production data for retraining
"""
import os
import json
from datetime import datetime
from database import get_annotated_images
from cloud_storage import download_images

def export_retraining_dataset(output_dir, version):
    """
    Export dataset for retraining
    
    Args:
        output_dir: Local directory to save dataset
        version: Dataset version (e.g., 'v2')
    """
    # Get all annotated images since last training
    images = get_annotated_images(
        since_date='2026-02-15',  # Last training date
        min_quality_score=0.8,  # Only high-quality annotations
        verified_only=True  # Only images verified by 2+ annotators
    )
    
    # Download images from cloud storage
    download_images(images, output_dir)
    
    # Create manifest file
    manifest = {
        'dataset_version': version,
        'created_date': datetime.now().isoformat(),
        'total_images': len(images),
        'class_distribution': calculate_distribution(images),
        'images': images
    }
    
    with open(f'{output_dir}/manifest.json', 'w') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"✅ Exported {len(images)} images to {output_dir}")
    return manifest
```

**Run Command:**
```bash
python ml/scripts/export_training_data.py --version v2 --output data/v2_dataset
```

### 3.2 Combine with Original Dataset

**Original Dataset:**
- Location: `ml/data/Plant-Disease-Expert/`
- Size: 11,336 images
- Classes: 11 deficiency types

**New Production Data:**
- Location: `ml/data/v2_dataset/`
- Size: 5,000+ images
- Classes: Same 11 types (verified)

**Combination Strategy:**
```python
# ml/scripts/combine_datasets.py
import shutil
from pathlib import Path

def combine_datasets(original_path, new_path, output_path):
    """
    Combine original training data with new production data
    """
    output_path = Path(output_path)
    
    # Copy original dataset
    print("Copying original dataset...")
    shutil.copytree(original_path, output_path)
    
    # Add new images to each class folder
    print("Adding new production images...")
    for class_folder in Path(new_path).iterdir():
        if class_folder.is_dir():
            dest_folder = output_path / class_folder.name
            dest_folder.mkdir(exist_ok=True)
            
            for img in class_folder.glob('*.jpg'):
                # Rename to avoid conflicts
                new_name = f"prod_{img.name}"
                shutil.copy(img, dest_folder / new_name)
    
    print(f"✅ Combined dataset saved to {output_path}")
    return output_path
```

### 3.3 Train/Valid/Test Split

**Strategy:** Ensure new data distributed across all splits

```python
# ml/scripts/create_splits.py
from sklearn.model_selection import train_test_split

def create_splits(dataset_path, train_ratio=0.7, valid_ratio=0.15):
    """
    Create train/valid/test splits ensuring new data in all sets
    """
    # Split ratios: 70% train, 15% valid, 15% test
    # Ensure stratification by class
    # Ensure mix of original + production data in each split
    
    # ... implementation details ...
    
    return train_data, valid_data, test_data
```

### 3.4 Data Quality Validation

**Automated Checks:**
```python
# ml/scripts/validate_dataset.py

def validate_dataset(dataset_path):
    """
    Run validation checks on dataset before training
    """
    checks = []
    
    # Check 1: No corrupted images
    corrupted = find_corrupted_images(dataset_path)
    checks.append(('Corrupted Images', len(corrupted) == 0))
    
    # Check 2: Class balance
    distribution = get_class_distribution(dataset_path)
    min_class = min(distribution.values())
    max_class = max(distribution.values())
    balance_ratio = min_class / max_class
    checks.append(('Class Balance', balance_ratio > 0.3))
    
    # Check 3: Minimum images per class
    checks.append(('Min Images/Class', min_class > 500))
    
    # Check 4: Image quality
    avg_quality = check_image_quality(dataset_path)
    checks.append(('Image Quality', avg_quality > 0.8))
    
    # Print results
    for check_name, passed in checks:
        status = "✅" if passed else "❌"
        print(f"{status} {check_name}")
    
    return all(status for _, status in checks)
```

---

## 4. Model Retraining Process

### 4.1 Environment Setup

**Platform:** Google Colab (same as original training)

**Notebook:** `ml/notebooks/RETRAINING_NOTEBOOK.py`

**Steps:**
1. Upload combined dataset to Google Drive
2. Open Colab notebook
3. Set runtime to T4 GPU
4. Mount Google Drive
5. Install dependencies

```python
# Install packages
!pip install tensorflow==2.15.0 scikit-learn matplotlib seaborn

# Mount Drive
from google.colab import drive
drive.mount('/content/drive')

# Set paths
DATASET_PATH = '/content/drive/MyDrive/NutriPlot/v2_dataset'
MODEL_OUTPUT_PATH = '/content/drive/MyDrive/NutriPlot/models'
```

### 4.2 Transfer Learning Configuration

**Strategy:** Fine-tune existing v1 model (not train from scratch)

```python
# Load existing model
from tensorflow import keras

print("Loading existing model v1...")
base_model = keras.models.load_model('nutriplot_model_v1.h5')

# Unfreeze top layers for fine-tuning
for layer in base_model.layers[-20:]:  # Unfreeze last 20 layers
    layer.trainable = True

# Compile with lower learning rate
base_model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=1e-5),  # Lower LR
    loss='categorical_crossentropy',
    metrics=['accuracy']
)
```

**Why Transfer Learning:**
- Faster training (5-10 epochs vs 20)
- Leverages existing knowledge
- Lower risk of catastrophic forgetting
- Better performance with limited new data

### 4.3 Training Configuration

**Hyperparameters:**
```python
BATCH_SIZE = 32
EPOCHS = 10  # Fewer epochs for fine-tuning
LEARNING_RATE = 1e-5  # Lower than initial training (1e-4)
EARLY_STOPPING_PATIENCE = 3
```

**Data Augmentation:**
```python
# Same augmentation as v1 training
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest'
)
```

**Callbacks:**
```python
callbacks = [
    keras.callbacks.EarlyStopping(
        monitor='val_accuracy',
        patience=3,
        restore_best_weights=True
    ),
    keras.callbacks.ModelCheckpoint(
        'nutriplot_model_v2_best.h5',
        save_best_only=True,
        monitor='val_accuracy'
    ),
    keras.callbacks.TensorBoard(
        log_dir='./logs',
        histogram_freq=1
    )
]
```

### 4.4 Training Execution

```python
print("Starting model retraining (v1 → v2)...")
print(f"Training on {train_generator.samples} images")
print(f"Validation on {valid_generator.samples} images")

history = model.fit(
    train_generator,
    epochs=EPOCHS,
    validation_data=valid_generator,
    callbacks=callbacks,
    verbose=1
)

print("✅ Training complete!")
```

**Expected Training Time:** 10-15 minutes (10 epochs on T4 GPU)

---

## 5. Model Evaluation

### 5.1 Validation Metrics

**Minimum Requirements for v2:**
- Test Accuracy: ≥99% (maintain v1 performance)
- Validation Accuracy: ≥99%
- No class with <95% accuracy
- Inference time: <100ms (maintain speed)

**Evaluation Script:**
```python
# Evaluate on test set
test_loss, test_accuracy = model.evaluate(test_generator)
print(f"Test Accuracy: {test_accuracy:.2%}")

# Per-class metrics
from sklearn.metrics import classification_report, confusion_matrix

y_pred = model.predict(test_generator)
y_pred_classes = np.argmax(y_pred, axis=1)
y_true = test_generator.classes

print("\nClassification Report:")
print(classification_report(y_true, y_pred_classes, target_names=class_names))

# Confusion matrix
cm = confusion_matrix(y_true, y_pred_classes)
plot_confusion_matrix(cm, class_names)
```

### 5.2 A/B Test Preparation

**Compare v1 vs v2 on held-out production data:**

```python
# Load both models
model_v1 = keras.models.load_model('nutriplot_model_v1.h5')
model_v2 = keras.models.load_model('nutriplot_model_v2.h5')

# Test on production images (not in training)
production_test_images = load_production_test_set()  # e.g., 500 images

# Compare predictions
results = compare_models(model_v1, model_v2, production_test_images)

print(f"v1 Accuracy: {results['v1_accuracy']:.2%}")
print(f"v2 Accuracy: {results['v2_accuracy']:.2%}")
print(f"v2 Improvement: {results['improvement']:.2%}")
```

**Decision Criteria:**
- If v2 accuracy ≥ v1 accuracy: Proceed to deployment
- If v2 accuracy < v1 accuracy: Investigate, likely do not deploy

### 5.3 Regression Testing

**Test Cases:**
```python
# Test on original validation set (ensure no regression)
original_val_accuracy = model_v2.evaluate(original_validation_set)

# Must maintain ≥98% on original data
assert original_val_accuracy >= 0.98, "Regression detected!"

# Test edge cases
edge_cases = load_edge_case_images()
edge_case_results = test_edge_cases(model_v2, edge_cases)

# Test inference speed
import time
speeds = []
for img in test_images[:100]:
    start = time.time()
    model_v2.predict(img)
    speeds.append((time.time() - start) * 1000)

avg_speed = np.mean(speeds)
print(f"Average inference time: {avg_speed:.2f}ms")
assert avg_speed < 100, "Inference too slow!"
```

---

## 6. Model Versioning and Documentation

### 6.1 Version Naming

**Format:** `v{major}.{minor}.{patch}`

**Examples:**
- v1.0.0 - Initial production model
- v2.0.0 - Major retraining with 5,000+ new images
- v2.1.0 - Minor fine-tuning on specific class
- v2.0.1 - Patch (bug fix, no retraining)

**Current:** v1.0.0 → v2.0.0

### 6.2 Model Metadata

**File:** `ml/models/nutriplot_model_v2_info.json`

```json
{
  "model_version": "2.0.0",
  "created_date": "2026-05-15",
  "base_model": "v1.0.0",
  "training_type": "fine-tuning",
  "architecture": "MobileNetV2 + custom head",
  "input_shape": [224, 224, 3],
  "num_classes": 11,
  "class_names": ["Nitrogen Deficiency", "Phosphorus Deficiency", ...],
  "performance": {
    "test_accuracy": 0.9920,
    "validation_accuracy": 0.9935,
    "train_accuracy": 0.9968,
    "avg_inference_time_ms": 68.3,
    "model_size_mb": 13.8
  },
  "training_data": {
    "total_images": 16420,
    "original_dataset": 11336,
    "new_production_data": 5084,
    "train_split": 0.70,
    "valid_split": 0.15,
    "test_split": 0.15
  },
  "training_config": {
    "epochs": 10,
    "batch_size": 32,
    "learning_rate": 1e-5,
    "optimizer": "Adam",
    "early_stopping": true
  },
  "improvements_over_v1": [
    "Better handling of low-light images",
    "Improved nitrogen vs potassium distinction",
    "+2.3% accuracy on production test set"
  ],
  "checksum_md5": "def456...",
  "deployed_date": null,
  "deployment_status": "testing"
}
```

### 6.3 Git Tagging

```bash
# Tag model version
git tag -a v2.0.0 -m "Model v2.0.0 - Retrained with 5K production images"
git push origin v2.0.0

# Update model file in Git LFS
git lfs track "ml/models/nutriplot_model_v2.h5"
git add ml/models/nutriplot_model_v2.h5
git commit -m "Add model v2.0.0 (fine-tuned on production data)"
git push
```

---

## 7. Deployment Process

### 7.1 Staging Deployment

**Environment:** Staging server (copy of production)

**Steps:**
1. Upload model v2 to staging server
2. Update `MODEL_PATH` in staging config
3. Restart ML service
4. Run automated tests
5. Manual smoke testing

**Automated Tests:**
```bash
# Run test suite on staging
cd backend
python test_ml_integration.py --model-version v2
python test_ml_error_handling.py --model-version v2
```

### 7.2 A/B Testing in Production

**Strategy:** 10% traffic to v2, 90% to v1 for 1 week

**Implementation:**
```python
# backend/services/ml_engine.py

def get_model_version_for_request():
    """
    Randomly assign model version based on A/B test config
    """
    import random
    
    # 10% get v2, 90% get v1
    if random.random() < 0.10:
        return "v2.0.0"
    else:
        return "v1.0.0"

# In predict() method
model_version = get_model_version_for_request()
model = load_model_version(model_version)
```

**Monitoring Metrics:**
- Accuracy (via user feedback)
- Inference time
- Error rate
- User satisfaction

**Decision After 1 Week:**
- If v2 metrics ≥ v1 metrics: Ramp up to 50%, then 100%
- If v2 metrics < v1 metrics: Investigate, possibly rollback

### 7.3 Full Production Deployment

**Once A/B test successful:**

```bash
# Update production config
# backend/config.py
MODEL_VERSION = "v2.0.0"
MODEL_PATH = "ml/models/nutriplot_model_v2.h5"

# Deploy
git pull
systemctl restart nutriplot-api  # Or equivalent
```

**Post-Deployment Checklist:**
- [ ] Model loaded successfully (check logs)
- [ ] First prediction successful
- [ ] Inference time within threshold
- [ ] No errors in logs for 1 hour
- [ ] Monitor dashboard shows normal metrics

### 7.4 Rollback Plan

**If critical issue discovered:**

```bash
# Quick rollback to v1
# backend/config.py
MODEL_VERSION = "v1.0.0"
MODEL_PATH = "ml/models/nutriplot_model_v1.h5"

# Restart service
systemctl restart nutriplot-api

# Alert team
# Post-mortem: analyze what went wrong
```

**Rollback Triggers:**
- Error rate >5%
- Inference time >200ms
- Accuracy drop >3% (from user feedback)
- Critical bug discovered

---

## 8. Continuous Monitoring Post-Deployment

### 8.1 First 24 Hours (High Alert)

**Monitor Every Hour:**
- Prediction count
- Average confidence
- Error rate
- Inference time
- User feedback (if any)

**Alert Thresholds:**
- Error rate >2%
- Avg inference time >150ms
- Any critical errors

### 8.2 First Week (Active Monitoring)

**Monitor Daily:**
- Cumulative statistics
- User feedback trends
- Comparison to v1 baseline
- Class distribution of predictions

### 8.3 Ongoing Monitoring

**Monitor Weekly:**
- Model performance trends
- Data drift detection
- New edge cases identified
- User feedback accumulation

**Monthly Review:**
- Comprehensive performance report
- Decision on next retraining
- Update improvement roadmap

---

## 9. Model Comparison Framework

### 9.1 Comparison Metrics

**For each model version, track:**

| Metric | v1.0.0 | v2.0.0 | Change |
|--------|--------|--------|--------|
| Test Accuracy | 99.00% | 99.20% | +0.20% |
| Avg Inference (ms) | 64.86 | 68.30 | +3.44 |
| Model Size (MB) | 13.8 | 13.8 | 0 |
| Production Accuracy* | 94.2% | 96.5% | +2.3% |
| User Feedback Rate | 5.2% | 5.8% | +0.6% |
| Correction Rate | 8.3% | 5.7% | -2.6% ✅ |

*Based on user corrections

### 9.2 Comparison Dashboard

**Tool:** Streamlit dashboard for model comparison

**Features:**
- Side-by-side metric comparison
- Confidence distribution plots
- Per-class accuracy comparison
- Inference time distribution
- Example predictions (same images, both models)

### 9.3 Decision Making

**Model Selection Criteria:**
1. **Accuracy:** Higher is better (minimum: equal to previous)
2. **Speed:** Faster is better (maximum: 100ms)
3. **User Satisfaction:** Measured by correction rate (lower is better)
4. **Robustness:** Tested on edge cases

**Typical Decision:**
- If v2 accuracy ≥ v1 AND speed acceptable: Deploy v2
- If v2 only marginally better: May not be worth deployment risk
- If v2 significantly better on specific class: Consider targeted deployment

---

## 10. Retraining Schedule

### 10.1 Regular Cadence

**Recommended Schedule:**
- **Q1 (Feb-Apr):** Initial deployment (v1)
- **Q2 (May):** First retraining (v2) after 3 months + 5K images
- **Q3 (Aug):** Second retraining (v3) if triggered
- **Q4 (Nov):** Third retraining (v4) if triggered

**Minimum Frequency:** Every 6 months (even if metrics stable)
**Maximum Frequency:** Monthly (if continuous issues)

### 10.2 Off-Schedule Retraining

**Emergency Retraining Triggers:**
- Critical misclassification pattern (safety issue)
- Accuracy drop >10% (data drift)
- New disease/deficiency type needed urgently

**Expedited Process:** 2-3 days instead of 1-2 weeks

---

## 11. Documentation Requirements

### 11.1 Training Report

**For Each Retraining, Document:**

**File:** `ml/reports/v2_training_report.md`

**Sections:**
1. **Executive Summary:** Key results, decision to deploy
2. **Trigger:** Why was retraining initiated
3. **Data:** Dataset composition, quality metrics
4. **Training:** Configuration, duration, resources used
5. **Results:** Accuracy, speed, comparison to v1
6. **Evaluation:** Test results, edge case analysis
7. **Deployment:** A/B test results, rollout plan
8. **Recommendations:** Future improvements

### 11.2 Model Card

**File:** `ml/models/MODEL_CARD_v2.md`

**Following:** Google's Model Card format

**Includes:**
- Model details
- Intended use
- Limitations
- Training data
- Evaluation data
- Metrics
- Ethical considerations
- Caveats and recommendations

### 11.3 CHANGELOG

**File:** `ml/CHANGELOG.md`

```markdown
# Model Changelog

## [2.0.0] - 2026-05-15

### Added
- 5,084 new annotated production images
- Improved handling of low-light conditions
- Better nitrogen vs potassium distinction

### Changed
- Fine-tuned from v1 model (10 epochs)
- Updated model checksum

### Metrics
- Test Accuracy: 99.20% (+0.20% from v1)
- Production Accuracy: 96.5% (+2.3% from v1)
- Inference Time: 68.3ms (+3.4ms from v1)

### Deployment
- A/B tested 2026-05-15 to 2026-05-22
- Full deployment: 2026-05-23

## [1.0.0] - 2026-02-15

- Initial production model
- 11,336 training images
- 99% test accuracy
```

---

## 12. Success Criteria

**After First Retraining (v2):**
- ✅ Model accuracy maintained or improved
- ✅ Inference speed <100ms
- ✅ A/B test shows improvement or parity
- ✅ Deployed to production without issues
- ✅ Complete documentation created
- ✅ Team trained on retraining process

**Long-term (after 3-4 retrainings):**
- ✅ Retraining process streamlined (<1 day)
- ✅ Automated validation pipeline
- ✅ Clear decision framework for deployment
- ✅ Historical model comparison data rich
- ✅ User feedback consistently positive

---

## 13. Tools and Resources

**Required:**
- Google Colab (T4 GPU): Training environment
- PostgreSQL: Production data storage
- Cloud Storage (S3/GCS): Image storage
- Git + Git LFS: Version control
- Python scripts: Automation

**Optional:**
- MLflow: Experiment tracking
- Weights & Biases: Training visualization
- TensorBoard: Training monitoring
- DVC: Data version control

---

## 14. Team Responsibilities

**ML Engineer:**
- Execute retraining
- Evaluate model quality
- Create documentation
- Deploy to staging/production

**Backend Engineer:**
- Implement A/B testing
- Monitor production metrics
- Handle rollback if needed

**Data Annotators:**
- Provide high-quality labels
- Verify edge cases

**Product Manager:**
- Approve retraining decision
- Review performance reports
- Prioritize improvements

---

## Appendix: Quick Reference

**Retraining Checklist:**
1. ✅ Verify trigger conditions met
2. ✅ Export production data
3. ✅ Validate data quality
4. ✅ Combine with original dataset
5. ✅ Load base model (v1)
6. ✅ Fine-tune (10 epochs)
7. ✅ Evaluate on test set
8. ✅ Compare to previous version
9. ✅ Deploy to staging
10. ✅ A/B test in production
11. ✅ Full deployment (if successful)
12. ✅ Update documentation
13. ✅ Monitor for 1 week

**Time Estimate:** 1-2 days of ML engineer time

**Next Retraining:** Estimated May 2026 (3 months + 5K images)
