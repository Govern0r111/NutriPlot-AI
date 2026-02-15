# Severity Classification Implementation - Phase 18.2

**Purpose:** Add severity assessment to deficiency predictions (Mild, Moderate, Severe) to help farmers prioritize treatment.

**Date:** February 15, 2026  
**Current Model:** Binary deficiency detection (v1.0.0)  
**Target:** Deficiency + Severity (v2.x.x or v3.0.0)

---

## 1. Problem Statement

### 1.1 Why Severity Matters

**Current System:**
```
Prediction: "Nitrogen Deficiency: 92%"
```

**Problems:**
- Doesn't indicate urgency
- Can't prioritize treatment
- Mild deficiency may not need immediate action
- Severe deficiency requires urgent intervention

**Desired Output:**
```
Prediction: "Nitrogen Deficiency (SEVERE): 92%"
Severity Score: 8.2/10
Recommendation: "Immediate intervention required"
```

### 1.2 Real-World Impact

| Severity | Symptoms | Action | Timeline |
|----------|----------|--------|----------|
| **Mild** (0-3) | Early yellowing, slight discoloration | Monitor, adjust future fertilization | 1-2 weeks |
| **Moderate** (4-6) | Visible yellowing, reduced growth | Apply fertilizer soon | 3-7 days |
| **Severe** (7-10) | Widespread yellowing, stunted growth | Immediate treatment needed | 1-2 days |

---

## 2. Approaches to Severity Classification

### 2.1 Approach Comparison

| Approach | Pros | Cons | Recommended |
|----------|------|------|-------------|
| **Regression** | Continuous score (0-10) | Requires precise annotations | ⭐ Yes |
| **Ordinal Classification** | Respects ordering (mild < moderate < severe) | Complex loss function | Possibly |
| **Multi-Class** | Simple (3 classes) | Ignores ordering | No |

### 2.2 Recommended: Multi-Task Learning

**Architecture:**
```
Input Image
    ↓
Base CNN (MobileNetV2)
    ↓
    ├─→ Deficiency Classification (Sigmoid/Softmax)
    └─→ Severity Regression (Linear, 0-10 scale)
```

**Why Multi-Task?**
- Learn shared features
- Better generalization
- Single model, faster inference
- Severity conditioned on deficiency type

---

## 3. Model Architecture

### 3.1 Dual-Output Model

```python
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

def create_severity_model(num_deficiencies=11):
    """
    Create multi-task model for deficiency + severity prediction
    
    Returns:
        model: Keras model with two outputs
    """
    # Input
    inputs = keras.Input(shape=(224, 224, 3))
    
    # Base model (MobileNetV2)
    base_model = keras.applications.MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False
    
    # Preprocessing
    x = keras.applications.mobilenet_v2.preprocess_input(inputs)
    
    # Base features
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.2)(x)
    
    # Shared dense layer
    shared = layers.Dense(256, activation='relu', name='shared_features')(x)
    shared = layers.Dropout(0.2)(shared)
    
    # Output 1: Deficiency Classification
    deficiency_branch = layers.Dense(128, activation='relu')(shared)
    deficiency_output = layers.Dense(
        num_deficiencies, 
        activation='softmax',  # or sigmoid for multi-label
        name='deficiency'
    )(deficiency_branch)
    
    # Output 2: Severity Regression (0-10 scale)
    severity_branch = layers.Dense(64, activation='relu')(shared)
    severity_output = layers.Dense(
        1,  # Single continuous value
        activation='linear',  # No activation for regression
        name='severity'
    )(severity_branch)
    
    # Create model
    model = keras.Model(
        inputs=inputs,
        outputs={
            'deficiency': deficiency_output,
            'severity': severity_output
        }
    )
    
    return model, base_model


# Create model
model, base_model = create_severity_model()

# Compile with multiple losses
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=1e-4),
    loss={
        'deficiency': 'categorical_crossentropy',  # Classification loss
        'severity': 'mse'  # Regression loss (Mean Squared Error)
    },
    loss_weights={
        'deficiency': 1.0,  # Equal importance
        'severity': 0.5     # Can adjust weight
    },
    metrics={
        'deficiency': ['accuracy'],
        'severity': ['mae', 'mse']  # Mean Absolute Error, MSE
    }
)

model.summary()
```

### 3.2 Alternative: Severity-Aware Classification

**For 3-class severity (Mild/Moderate/Severe):**

```python
def create_severity_classifier(num_deficiencies=11):
    """
    Alternative: Joint deficiency + severity classification
    
    Output shape: (num_deficiencies, 3 severity levels)
    Example: Nitrogen × Mild, Nitrogen × Moderate, Nitrogen × Severe
    """
    # Same base architecture
    inputs = keras.Input(shape=(224, 224, 3))
    base_model = keras.applications.MobileNetV2(...)
    x = base_model(inputs)
    x = layers.GlobalAveragePooling2D()(x)
    
    # Joint output: deficiency × severity
    # Total classes = 11 deficiencies × 3 severities = 33
    outputs = layers.Dense(
        num_deficiencies * 3,
        activation='softmax'
    )(x)
    
    model = keras.Model(inputs, outputs)
    return model
```

---

## 4. Dataset Requirements

### 4.1 Severity Annotations Needed

**Annotation Format:**

```csv
image_path, deficiency, severity_score
image_001.jpg, Nitrogen Deficiency, 7.5
image_002.jpg, Healthy, 0.0
image_003.jpg, Phosphorus Deficiency, 3.2
image_004.jpg, Nitrogen Deficiency, 9.1
```

**Or categorical:**

```csv
image_path, deficiency, severity_class
image_001.jpg, Nitrogen Deficiency, Severe
image_002.jpg, Healthy, None
image_003.jpg, Phosphorus Deficiency, Mild
image_004.jpg, Nitrogen Deficiency, Severe
```

### 4.2 Annotation Guidelines

**Severity Scale Definition:**

**For Nitrogen Deficiency:**
- **0-1 (Healthy):** Normal green color
- **2-3 (Mild):** Slight yellowing of older leaves, >80% green
- **4-6 (Moderate):** Clear yellowing of 30-60% of leaves, some growth impact
- **7-9 (Severe):** Widespread yellowing >60%, stunted growth, burned tips
- **10 (Critical):** Entire plant yellow/white, severe stunting, near death

**For Phosphorus Deficiency:**
- **0-1 (Healthy):** Normal green color
- **2-3 (Mild):** Slight purple tint on leaf edges
- **4-6 (Moderate):** Dark purple/bronze coloring on 30-60% of leaves
- **7-9 (Severe):** Widespread purple, stunted growth, small leaves
- **10 (Critical):** Entire plant dark purple/red, severely stunted

**For Each Deficiency:**
Create similar scales based on:
- Percentage of affected tissue
- Intensity of discoloration
- Growth impact (stunting, size reduction)
- Presence of necrosis (tissue death)

### 4.3 Annotation Tool Configuration

**Label Studio with Severity:**

```xml
<View>
  <Image name="image" value="$image"/>
  
  <!-- Deficiency Selection -->
  <Choices name="deficiency" toName="image" choice="single-radio">
    <Choice value="Healthy"/>
    <Choice value="Nitrogen Deficiency"/>
    <Choice value="Phosphorus Deficiency"/>
    <!-- ... other deficiencies ... -->
  </Choices>
  
  <!-- Severity Slider (conditional on deficiency) -->
  <Number name="severity" toName="image" 
          min="0" max="10" step="0.5" 
          defaultValue="5"/>
  
  <!-- Or categorical -->
  <Choices name="severity_class" toName="image" 
           choice="single-radio" visibleWhen="deficiency!=Healthy">
    <Choice value="Mild (1-3)"/>
    <Choice value="Moderate (4-6)"/>
    <Choice value="Severe (7-10)"/>
  </Choices>
  
  <!-- Reference Images -->
  <View style="padding: 10px">
    <h4>Reference Examples:</h4>
    <img src="/static/severity_guide.png" width="300"/>
  </View>
</View>
```

### 4.4 Inter-Annotator Agreement

**For Continuous Scores (0-10):**
- Calculate Mean Absolute Difference (MAD)
- Target: MAD < 1.5 (annotators within 1.5 points)

**For Categorical (Mild/Moderate/Severe):**
- Cohen's Kappa > 0.75
- Confusion matrix between annotators

---

## 5. Training Process

### 5.1 Data Generator with Severity Labels

```python
class SeverityDataGenerator(keras.utils.Sequence):
    """
    Data generator for deficiency + severity multi-task learning
    """
    
    def __init__(self, image_paths, deficiency_labels, severity_scores, 
                 batch_size=32, augment=False):
        self.image_paths = image_paths
        self.deficiency_labels = deficiency_labels  # One-hot encoded
        self.severity_scores = severity_scores  # Continuous 0-10
        self.batch_size = batch_size
        self.augment = augment
        self.indexes = np.arange(len(image_paths))
    
    def __getitem__(self, index):
        batch_indexes = self.indexes[
            index * self.batch_size:(index + 1) * self.batch_size
        ]
        
        images = []
        deficiencies = []
        severities = []
        
        for idx in batch_indexes:
            # Load and preprocess image
            img = keras.preprocessing.image.load_img(
                self.image_paths[idx],
                target_size=(224, 224)
            )
            img_array = keras.preprocessing.image.img_to_array(img)
            
            if self.augment:
                img_array = self.augment_image(img_array)
            
            images.append(img_array)
            deficiencies.append(self.deficiency_labels[idx])
            severities.append(self.severity_scores[idx])
        
        # Preprocess
        images = np.array(images)
        images = keras.applications.mobilenet_v2.preprocess_input(images)
        
        # Return multi-output format
        return images, {
            'deficiency': np.array(deficiencies),
            'severity': np.array(severities).reshape(-1, 1)  # Shape: (batch, 1)
        }


# Create generators
train_gen = SeverityDataGenerator(
    train_paths, train_deficiencies, train_severities,
    batch_size=32, augment=True
)

valid_gen = SeverityDataGenerator(
    valid_paths, valid_deficiencies, valid_severities,
    batch_size=32, augment=False
)
```

### 5.2 Custom Loss Functions

**Option 1: Weighted MSE (emphasize severe cases)**

```python
def weighted_mse(y_true, y_pred):
    """
    MSE with higher weight for severe cases
    """
    # Weight increases with severity
    weights = 1.0 + (y_true / 10.0)  # Weight range: 1.0 to 2.0
    
    squared_error = tf.square(y_true - y_pred)
    weighted_error = squared_error * weights
    
    return tf.reduce_mean(weighted_error)
```

**Option 2: Huber Loss (robust to outliers)**

```python
def severity_huber_loss(delta=1.0):
    """
    Huber loss for severity regression
    Less sensitive to outlier annotations
    """
    def loss(y_true, y_pred):
        error = y_true - y_pred
        is_small_error = tf.abs(error) <= delta
        
        small_error_loss = tf.square(error) / 2
        large_error_loss = delta * (tf.abs(error) - delta / 2)
        
        return tf.where(is_small_error, small_error_loss, large_error_loss)
    
    return loss
```

**Option 3: Ordinal Regression Loss**

```python
def ordinal_regression_loss(num_thresholds=9):
    """
    For learning ordered severity levels
    Treats severity as ordered categories
    """
    def loss(y_true, y_pred):
        # Convert continuous severity to thresholds
        # E.g., severity 7.5 → [1,1,1,1,1,1,1,1,0,0] (first 7 thresholds exceeded)
        thresholds = tf.range(1, num_thresholds + 1, dtype=tf.float32)
        cumulative_probs = tf.sigmoid(y_pred - thresholds)
        
        # Binary crossentropy for each threshold
        y_ordinal = tf.cast(y_true > thresholds, tf.float32)
        bce = tf.keras.losses.binary_crossentropy(y_ordinal, cumulative_probs)
        
        return tf.reduce_mean(bce)
    
    return loss
```

### 5.3 Training Script

```python
# Train model
history = model.fit(
    train_gen,
    epochs=30,
    validation_data=valid_gen,
    callbacks=[
        keras.callbacks.EarlyStopping(
            monitor='val_severity_mae',
            patience=5,
            restore_best_weights=True
        ),
        keras.callbacks.ModelCheckpoint(
            'nutriplot_severity_best.h5',
            save_best_only=True,
            monitor='val_severity_mae'
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3
        )
    ],
    verbose=1
)

# Evaluate
test_results = model.evaluate(test_gen)
print(f"Deficiency Accuracy: {test_results[1]:.3f}")
print(f"Severity MAE: {test_results[2]:.3f}")
```

---

## 6. Inference and Integration

### 6.1 Prediction Function

```python
def predict_with_severity(model, image_bytes, class_names):
    """
    Predict deficiency and severity
    
    Returns:
        dict with deficiency, severity score, and recommendations
    """
    from services.ml_engine import preprocess_image
    
    # Preprocess
    preprocessed = preprocess_image(image_bytes)
    
    # Predict
    predictions = model.predict(preprocessed)
    
    deficiency_probs = predictions['deficiency'][0]
    severity_score = predictions['severity'][0][0]
    
    # Get predicted deficiency
    deficiency_idx = np.argmax(deficiency_probs)
    deficiency_name = class_names[deficiency_idx]
    deficiency_confidence = deficiency_probs[deficiency_idx]
    
    # Clip severity to valid range
    severity_score = np.clip(severity_score, 0.0, 10.0)
    
    # Determine severity category
    if severity_score < 3:
        severity_category = "Mild"
        urgency = "low"
        action_timeline = "1-2 weeks"
    elif severity_score < 7:
        severity_category = "Moderate"
        urgency = "medium"
        action_timeline = "3-7 days"
    else:
        severity_category = "Severe"
        urgency = "high"
        action_timeline = "1-2 days"
    
    # Generate recommendation
    recommendation = generate_recommendation(
        deficiency_name, 
        severity_score, 
        severity_category
    )
    
    return {
        'deficiency': deficiency_name,
        'deficiency_confidence': float(deficiency_confidence),
        'severity_score': float(severity_score),
        'severity_category': severity_category,
        'urgency': urgency,
        'action_timeline': action_timeline,
        'recommendation': recommendation,
        'all_deficiency_probs': deficiency_probs.tolist()
    }


def generate_recommendation(deficiency, severity_score, category):
    """Generate treatment recommendation based on severity"""
    
    if deficiency == "Healthy":
        return "No treatment needed. Continue regular maintenance."
    
    base_treatment = {
        "Nitrogen Deficiency": "Apply nitrogen-rich fertilizer (urea, ammonium nitrate)",
        "Phosphorus Deficiency": "Apply phosphorus fertilizer (superphosphate, bone meal)",
        "Potassium Deficiency": "Apply potassium fertilizer (potash, potassium sulfate)",
        # ... other deficiencies ...
    }
    
    treatment = base_treatment.get(deficiency, "Consult agronomist")
    
    if category == "Mild":
        return f"{treatment}. Monitor progress over next 1-2 weeks."
    elif category == "Moderate":
        return f"{treatment} within 3-7 days. Reapply if symptoms persist."
    else:  # Severe
        return f"URGENT: {treatment} immediately. Consider emergency foliar spray for faster uptake. Consult agronomist if no improvement in 3-5 days."
```

### 6.2 API Response Format

```json
{
  "deficiency": "Nitrogen Deficiency",
  "deficiency_confidence": 0.91,
  "severity_score": 7.8,
  "severity_category": "Severe",
  "urgency": "high",
  "action_timeline": "1-2 days",
  "recommendation": "URGENT: Apply nitrogen-rich fertilizer immediately. Consider emergency foliar spray for faster uptake. Consult agronomist if no improvement in 3-5 days.",
  "visual_indicators": {
    "affected_area": "65%",
    "color_change": "Severe yellowing",
    "growth_impact": "Visible stunting"
  },
  "all_deficiency_probs": [0.02, 0.91, 0.03, ...],
  "processing_time_ms": 78.3,
  "model_version": "3.0.0-severity"
}
```

---

## 7. Evaluation

### 7.1 Severity-Specific Metrics

**Regression Metrics:**
- **MAE (Mean Absolute Error):** Average error in severity score
  - Target: <1.0 (within 1 point on 0-10 scale)
- **RMSE:** Root mean squared error
  - Target: <1.5
- **R² Score:** Proportion of variance explained
  - Target: >0.75

**Classification Metrics (if using categories):**
- Accuracy for Mild/Moderate/Severe
- Per-category precision/recall
- Confusion matrix

### 7.2 Clinical Validation

**Expert Agreement Study:**
1. Select 200 diverse test images
2. Get severity ratings from 3 agronomists
3. Compare model predictions to expert consensus
4. Calculate agreement metrics

**Target:** 80%+ agreement within 1 severity level

### 7.3 Evaluation Script

```python
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Predict on test set
predictions = model.predict(test_gen)
y_true_severity = test_severities
y_pred_severity = predictions['severity'].flatten()

# Regression metrics
mae = mean_absolute_error(y_true_severity, y_pred_severity)
rmse = np.sqrt(mean_squared_error(y_true_severity, y_pred_severity))
r2 = r2_score(y_true_severity, y_pred_severity)

print(f"Severity Prediction Metrics:")
print(f"  MAE: {mae:.3f}")
print(f"  RMSE: {rmse:.3f}")
print(f"  R²: {r2:.3f}")

# Categorical agreement (within 1 severity level)
tolerance = 1.0
correct_within_tolerance = np.abs(y_true_severity - y_pred_severity) <= tolerance
accuracy_within_1 = correct_within_tolerance.mean()
print(f"  Accuracy (±1 level): {accuracy_within_1:.1%}")

# Severity category confusion matrix
def severity_to_category(score):
    if score < 3:
        return "Mild"
    elif score < 7:
        return "Moderate"
    else:
        return "Severe"

y_true_cat = [severity_to_category(s) for s in y_true_severity]
y_pred_cat = [severity_to_category(s) for s in y_pred_severity]

from sklearn.metrics import confusion_matrix, classification_report
cm = confusion_matrix(y_true_cat, y_pred_cat, labels=["Mild", "Moderate", "Severe"])
print("\nSeverity Category Confusion Matrix:")
print(cm)
print("\n", classification_report(y_true_cat, y_pred_cat))
```

---

## 8. Challenges and Solutions

### 8.1 Annotation Subjectivity

**Problem:** Different annotators may disagree on severity

**Solutions:**
- Detailed annotation guidelines with reference images
- Multiple annotators per image (consensus)
- Regular calibration sessions
- Accept some variance (use robust loss functions)

### 8.2 Severity Distribution Imbalance

**Problem:** Most images may be mild/moderate, few severe

**Solution:**
- Actively collect severe cases from farmers
- Data augmentation for severe cases
- Weighted loss to emphasize severe predictions

### 8.3 Confounding Factors

**Problem:** Severity affected by lighting, age, variety

**Solutions:**
- Collect diverse images
- Normalize for lighting (preprocessing)
- Include metadata (plant age, variety) if available
- Focus on relative symptoms, not absolute color

---

## 9. Implementation Roadmap

### Phase 1: Pilot Annotation (2 weeks)
- [ ] Create severity annotation guidelines
- [ ] Annotate 200 images with severity scores
- [ ] Calculate inter-annotator agreement
- [ ] Refine guidelines based on results

### Phase 2: Full Annotation (4-6 weeks)
- [ ] Annotate 3,000-5,000 images with severity
- [ ] Quality control (>80% agreement)
- [ ] Balance severity distribution

### Phase 3: Model Development (2 weeks)
- [ ] Implement multi-task architecture
- [ ] Train initial severity model
- [ ] Evaluate and tune hyperparameters

### Phase 4: Validation (1-2 weeks)
- [ ] Expert validation study (200 images)
- [ ] Calculate agreement with agronomists
- [ ] Iterate based on feedback

### Phase 5: Integration (1 week)
- [ ] Update API with severity output
- [ ] Modify frontend to display severity
- [ ] Add urgency indicators and recommendations

### Phase 6: Deployment (1 week)
- [ ] A/B test with users
- [ ] Monitor prediction quality
- [ ] Collect user feedback

**Total Timeline:** 10-14 weeks

---

## 10. Success Criteria

**Phase 18.2 Complete When:**

✅ Severity annotations for 3,000+ images  
✅ Model MAE < 1.0 on test set  
✅ Expert agreement > 80% (±1 level)  
✅ API returns severity score and category  
✅ Frontend displays urgency and timeline  
✅ Treatment recommendations generated  
✅ User testing shows value  
✅ Documentation complete

**Expected Impact:**

- **Actionable insights:** Farmers know when to treat
- **Prioritization:** Focus on severe cases first
- **Cost savings:** Avoid over-treating mild cases
- **User trust:** More nuanced, useful predictions

---

## 11. Cost Estimation

**Annotation:**
- 5,000 images × $0.35 (more complex) = $1,750
- Expert validation: $500
- **Total:** $2,250

**Training:**
- Eng time: 30 hours @ $50/hr = $1,500
- Compute: $20
- **Total:** $1,520

**Expert Validation Study:**
- 3 agronomists × 3 hours × $100/hr = $900

**Total Phase Cost:** ~$4,670

**ROI:** Very high (critical feature for practical use)

---

## 12. Future Enhancements

### 12.1 Temporal Severity Tracking

**Track severity over time:**
```
Week 1: Severity 7.2 (Severe)
Week 2: Severity 5.1 (Moderate) ↓ Improving
Week 3: Severity 2.8 (Mild) ↓ Recovering
```

### 12.2 Treatment Response Prediction

**Predict treatment outcome:**
- Input: Current severity + treatment type
- Output: Expected severity in 1-2 weeks

### 12.3 Severity Heatmap

**Show severity gradient across leaf:**
- Not just overall score
- Identify most/least affected regions
- Guide targeted treatment

---

## Next Steps

1. **Pilot Study:** Annotate 200 images to test annotation protocol
2. **Baseline Analysis:** Current dataset severity distribution
3. **Go/No-Go:** If annotators can reach >75% agreement, proceed
4. **Full Implementation:** Follow roadmap

**Status:** 📋 Planning complete, ready for pilot  
**Priority:** HIGH (critical for practical farming application)  
**Recommendation:** Run pilot study alongside multi-deficiency (Phase 18.1)

---

**Integration with Phase 18.1 (Multi-Deficiency):**

If both implemented, final model:
```
Input: Leaf image
Output:
  - Deficiencies detected: [Nitrogen, Phosphorus]
  - Nitrogen severity: 7.8 (Severe)
  - Phosphorus severity: 4.2 (Moderate)
  - Primary concern: Nitrogen (higher severity)
  - Recommendation: Treat nitrogen urgently, phosphorus moderately
```

**Combined value:** Extremely high - tells farmers WHAT and HOW URGENT
