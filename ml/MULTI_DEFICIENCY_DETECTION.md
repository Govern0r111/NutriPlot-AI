# Multi-Deficiency Detection Implementation - Phase 18.1

**Purpose:** Enable the model to detect multiple nutrient deficiencies simultaneously in a single leaf image.

**Date:** February 15, 2026  
**Current Model:** Single-label classification (v1.0.0)  
**Target:** Multi-label classification (v2.0.0+)

---

## 1. Problem Statement

### 1.1 Current Limitation

**Current System (Single-Label):**
- Predicts ONE deficiency per image
- Forces choice even when multiple deficiencies present
- Real-world: Leaves often show multiple deficiencies simultaneously

**Example Real-World Scenario:**
```
Image shows:
- Yellowing (Nitrogen deficiency)
- Purple edges (Phosphorus deficiency)
- Brown spots (Potassium deficiency)

Current Model Output:
"Nitrogen Deficiency: 45%"  ❌ Misses other deficiencies

Desired Multi-Label Output:
- Nitrogen Deficiency: 85% ✓
- Phosphorus Deficiency: 70% ✓
- Potassium Deficiency: 60% ✓
```

---

## 2. Multi-Label Classification Approach

### 2.1 Key Differences

**Single-Label vs Multi-Label:**

| Aspect | Single-Label | Multi-Label |
|--------|--------------|-------------|
| Output Layer | Softmax (probabilities sum to 1) | Sigmoid (independent probabilities) |
| Loss Function | Categorical Crossentropy | Binary Crossentropy |
| Prediction | One class | Multiple classes |
| Label Format | [0, 0, 1, 0, ...] | [0, 1, 1, 0, ...] |

### 2.2 Architecture Changes

**Model Output Layer:**

```python
# Current (Single-Label)
output = Dense(num_classes, activation='softmax')(x)

# Multi-Label (New)
output = Dense(num_classes, activation='sigmoid')(x)
```

**Why Sigmoid?**
- Each output is independent probability [0, 1]
- Can have multiple probabilities >0.5
- Sum doesn't need to equal 1

---

## 3. Dataset Requirements

### 3.1 Multi-Label Annotations Needed

**Current Dataset:**
```
image_001.jpg → Nitrogen Deficiency
image_002.jpg → Healthy
image_003.jpg → Potassium Deficiency
```

**Multi-Label Dataset Needed:**
```
image_001.jpg → [Nitrogen: 1, Phosphorus: 0, Potassium: 0, Healthy: 0, ...]
image_002.jpg → [Nitrogen: 0, Phosphorus: 0, Potassium: 0, Healthy: 1, ...]
image_003.jpg → [Nitrogen: 1, Phosphorus: 1, Potassium: 0, Healthy: 0, ...]  ← Multiple!
```

### 3.2 Annotation Strategy

**Option 1: Re-annotate Existing Data**
- Review all 11,336 images
- Mark ALL visible deficiencies
- Cost: $0.20-0.50 per image × 11,336 = $2,267-5,668
- Time: 2-4 weeks with 2-3 annotators

**Option 2: Start with Production Data**
- Collect new images from production
- Annotate only new multi-deficiency cases
- Gradually build multi-label dataset
- Cost: Lower, incremental
- Time: 3-6 months to sufficient data

**Option 3: Weak Supervision (Recommended Start)**
- Use current single-label as primary label
- Infer additional labels from symptoms
- Bootstrap with high-confidence cases
- Manually verify borderline cases

### 3.3 Annotation Tool Configuration

**Label Studio Multi-Label Setup:**

```xml
<View>
  <Image name="image" value="$image"/>
  <Choices name="deficiencies" toName="image" choice="multiple">
    <Choice value="Healthy"/>
    <Choice value="Nitrogen Deficiency"/>
    <Choice value="Phosphorus Deficiency"/>
    <Choice value="Potassium Deficiency"/>
    <Choice value="Magnesium Deficiency"/>
    <Choice value="Calcium Deficiency"/>
    <Choice value="Iron Deficiency"/>
    <Choice value="Sulfur Deficiency"/>
    <Choice value="Manganese Deficiency"/>
    <Choice value="Zinc Deficiency"/>
    <Choice value="Boron Deficiency"/>
  </Choices>
  
  <Rating name="severity" toName="image" 
          max Value="3" icon="star" size="medium"/>
</View>
```

**Annotation Guidelines:**
```
For each image, select ALL visible deficiencies:
- Mark if ANY symptoms are present (even if mild)
- If unsure, mark with low severity rating
- If only one deficiency, select only that one
- Healthy = no deficiencies (mutually exclusive)

Inter-annotator agreement target: >85%
```

---

## 4. Model Architecture

### 4.1 Modified MobileNetV2 for Multi-Label

**File:** `ml/notebooks/MULTI_LABEL_TRAINING.py`

```python
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

def create_multilabel_model(num_classes=11):
    """
    Create multi-label classification model
    
    Based on MobileNetV2 with sigmoid output layer
    """
    # Load pre-trained MobileNetV2
    base_model = keras.applications.MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet'
    )
    
    # Freeze base model initially
    base_model.trainable = False
    
    # Build model
    inputs = keras.Input(shape=(224, 224, 3))
    
    # Preprocessing
    x = keras.applications.mobilenet_v2.preprocess_input(inputs)
    
    # Base model
    x = base_model(x, training=False)
    
    # Custom head for multi-label
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.2)(x)
    x = layers.Dense(128, activation='relu')(x)
    x = layers.Dropout(0.2)(x)
    
    # Output layer: SIGMOID for multi-label
    outputs = layers.Dense(num_classes, activation='sigmoid')(x)
    
    model = keras.Model(inputs, outputs)
    
    return model, base_model


# Create model
model, base_model = create_multilabel_model(num_classes=11)

# Compile with binary crossentropy
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=1e-4),
    loss='binary_crossentropy',  # ← Key difference
    metrics=[
        'binary_accuracy',
        keras.metrics.Precision(name='precision'),
        keras.metrics.Recall(name='recall'),
        keras.metrics.AUC(name='auc', multi_label=True)
    ]
)

model.summary()
```

### 4.2 Custom Metrics for Multi-Label

```python
def hamming_loss(y_true, y_pred):
    """
    Hamming loss: Fraction of labels that are incorrectly predicted
    Lower is better (0 = perfect)
    """
    threshold = 0.5
    y_pred_binary = tf.cast(y_pred > threshold, tf.float32)
    return tf.reduce_mean(tf.cast(tf.not_equal(y_true, y_pred_binary), tf.float32))


def subset_accuracy(y_true, y_pred):
    """
    Subset accuracy: Percentage of samples where ALL labels are correct
    Strictest metric
    """
    threshold = 0.5
    y_pred_binary = tf.cast(y_pred > threshold, tf.float32)
    return tf.reduce_mean(
        tf.cast(tf.reduce_all(tf.equal(y_true, y_pred_binary), axis=1), tf.float32)
    )


def f1_score(y_true, y_pred):
    """
    F1 score for multi-label classification
    """
    threshold = 0.5
    y_pred_binary = tf.cast(y_pred > threshold, tf.float32)
    
    tp = tf.reduce_sum(y_true * y_pred_binary, axis=0)
    fp = tf.reduce_sum((1 - y_true) * y_pred_binary, axis=0)
    fn = tf.reduce_sum(y_true * (1 - y_pred_binary), axis=0)
    
    precision = tp / (tp + fp + 1e-7)
    recall = tp / (tp + fn + 1e-7)
    f1 = 2 * precision * recall / (precision + recall + 1e-7)
    
    return tf.reduce_mean(f1)


# Add to model compilation
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=1e-4),
    loss='binary_crossentropy',
    metrics=[
        'binary_accuracy',
        keras.metrics.Precision(name='precision'),
        keras.metrics.Recall(name='recall'),
        keras.metrics.AUC(name='auc', multi_label=True),
        hamming_loss,
        subset_accuracy,
        f1_score
    ]
)
```

---

## 5. Training Process

### 5.1 Data Generator for Multi-Label

```python
class MultiLabelDataGenerator(keras.utils.Sequence):
    """
    Custom data generator for multi-label classification
    """
    
    def __init__(self, image_paths, labels, batch_size=32, 
                 image_size=(224, 224), augment=False):
        self.image_paths = image_paths
        self.labels = labels  # Shape: (num_samples, num_classes)
        self.batch_size = batch_size
        self.image_size = image_size
        self.augment = augment
        self.indexes = np.arange(len(self.image_paths))
        
        if augment:
            self.augmentor = ImageDataGenerator(
                rotation_range=20,
                width_shift_range=0.2,
                height_shift_range=0.2,
                shear_range=0.2,
                zoom_range=0.2,
                horizontal_flip=True,
                fill_mode='nearest'
            )
    
    def __len__(self):
        return int(np.ceil(len(self.image_paths) / self.batch_size))
    
    def __getitem__(self, index):
        # Get batch indexes
        batch_indexes = self.indexes[
            index * self.batch_size:(index + 1) * self.batch_size
        ]
        
        # Load images and labels
        images = []
        labels = []
        
        for idx in batch_indexes:
            # Load image
            img = keras.preprocessing.image.load_img(
                self.image_paths[idx],
                target_size=self.image_size
            )
            img_array = keras.preprocessing.image.img_to_array(img)
            
            # Augment if training
            if self.augment:
                img_array = self.augmentor.random_transform(img_array)
            
            images.append(img_array)
            labels.append(self.labels[idx])
        
        # Convert to arrays
        images = np.array(images)
        labels = np.array(labels)
        
        # Preprocess
        images = keras.applications.mobilenet_v2.preprocess_input(images)
        
        return images, labels
    
    def on_epoch_end(self):
        # Shuffle after each epoch
        np.random.shuffle(self.indexes)


# Example usage
train_generator = MultiLabelDataGenerator(
    train_image_paths,
    train_labels,  # Shape: (N, 11) with binary labels
    batch_size=32,
    augment=True
)

valid_generator = MultiLabelDataGenerator(
    valid_image_paths,
    valid_labels,
    batch_size=32,
    augment=False
)
```

### 5.2 Training Script

```python
# Load dataset
# Assume CSV format: image_path, nitrogen, phosphorus, potassium, ...
import pandas as pd

df = pd.read_csv('multi_label_annotations.csv')

# Extract labels
class_columns = [
    'Healthy', 'Nitrogen Deficiency', 'Phosphorus Deficiency',
    'Potassium Deficiency', 'Magnesium Deficiency', 'Calcium Deficiency',
    'Iron Deficiency', 'Sulfur Deficiency', 'Manganese Deficiency',
    'Zinc Deficiency', 'Boron Deficiency'
]

labels = df[class_columns].values  # Shape: (N, 11)

# Split data
from sklearn.model_selection import train_test_split

train_paths, temp_paths, train_labels, temp_labels = train_test_split(
    df['image_path'].values, labels, test_size=0.3, random_state=42
)

valid_paths, test_paths, valid_labels, test_labels = train_test_split(
    temp_paths, temp_labels, test_size=0.5, random_state=42
)

# Create generators
train_gen = MultiLabelDataGenerator(train_paths, train_labels, batch_size=32, augment=True)
valid_gen = MultiLabelDataGenerator(valid_paths, valid_labels, batch_size=32, augment=False)

# Callbacks
callbacks = [
    keras.callbacks.EarlyStopping(
        monitor='val_f1_score',
        patience=5,
        restore_best_weights=True,
        mode='max'
    ),
    keras.callbacks.ModelCheckpoint(
        'nutriplot_multilabel_best.h5',
        save_best_only=True,
        monitor='val_f1_score',
        mode='max'
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=3,
        min_lr=1e-7
    )
]

# Train
history = model.fit(
    train_gen,
    epochs=30,
    validation_data=valid_gen,
    callbacks=callbacks,
    verbose=1
)

print("✅ Training complete!")
```

---

## 6. Inference and API Integration

### 6.1 Multi-Label Prediction Function

```python
def predict_multilabel(model, image_bytes, threshold=0.5):
    """
    Predict multiple deficiencies from image
    
    Args:
        model: Multi-label classification model
        image_bytes: Raw image bytes
        threshold: Probability threshold for positive prediction
    
    Returns:
        dict: Detected deficiencies with probabilities
    """
    from services.ml_engine import preprocess_image
    
    # Preprocess
    preprocessed = preprocess_image(image_bytes)
    
    # Predict
    predictions = model.predict(preprocessed)[0]
    
    # Apply threshold
    detected_deficiencies = []
    
    for idx, prob in enumerate(predictions):
        if prob >= threshold:
            detected_deficiencies.append({
                'deficiency': class_names[idx],
                'probability': float(prob),
                'confidence': 'high' if prob > 0.8 else 'moderate'
            })
    
    # Sort by probability
    detected_deficiencies.sort(key=lambda x: x['probability'], reverse=True)
    
    # Determine primary and secondary
    result = {
        'detected_count': len(detected_deficiencies),
        'deficiencies': detected_deficiencies,
        'all_probabilities': predictions.tolist(),
        'threshold_used': threshold
    }
    
    if len(detected_deficiencies) > 0:
        result['primary_deficiency'] = detected_deficiencies[0]
        if len(detected_deficiencies) > 1:
            result['secondary_deficiencies'] = detected_deficiencies[1:]
    
    return result


# Example usage
result = predict_multilabel(model, image_bytes, threshold=0.5)

print(f"Detected {result['detected_count']} deficiency(ies):")
for deficiency in result['deficiencies']:
    print(f"  - {deficiency['deficiency']}: {deficiency['probability']:.1%}")
```

### 6.2 API Response Format

```json
{
  "detected_count": 2,
  "primary_deficiency": {
    "deficiency": "Nitrogen Deficiency",
    "probability": 0.87,
    "confidence": "high"
  },
  "secondary_deficiencies": [
    {
      "deficiency": "Phosphorus Deficiency",
      "probability": 0.68,
      "confidence": "moderate"
    }
  ],
  "deficiencies": [
    {
      "deficiency": "Nitrogen Deficiency",
      "probability": 0.87,
      "confidence": "high"
    },
    {
      "deficiency": "Phosphorus Deficiency",
      "probability": 0.68,
      "confidence": "moderate"
    }
  ],
  "all_probabilities": [0.02, 0.87, 0.68, 0.12, ...],
  "threshold_used": 0.5,
  "processing_time_ms": 73.5,
  "model_version": "2.0.0-multilabel"
}
```

---

## 7. Evaluation Metrics

### 7.1 Multi-Label Specific Metrics

**Metrics to Track:**

1. **Hamming Loss:** Average percentage of incorrectly predicted labels
   - Target: <10%

2. **Subset Accuracy:** Percentage where ALL labels exactly correct
   - Target: >70%

3. **F1 Score (Micro):** Overall F1 across all labels
   - Target: >85%

4. **Per-Class Precision/Recall:**
   - Each deficiency > 80% precision and recall

5. **Label Cardinality:** Average number of labels per sample
   - Should match dataset distribution

### 7.2 Evaluation Script

```python
from sklearn.metrics import (
    hamming_loss, classification_report,
    multilabel_confusion_matrix, f1_score
)

# Predict on test set
y_pred = model.predict(test_generator)
y_pred_binary = (y_pred > 0.5).astype(int)

# Hamming Loss
h_loss = hamming_loss(test_labels, y_pred_binary)
print(f"Hamming Loss: {h_loss:.3f}")

# F1 Scores
f1_micro = f1_score(test_labels, y_pred_binary, average='micro')
f1_macro = f1_score(test_labels, y_pred_binary, average='macro')
print(f"F1 Score (Micro): {f1_micro:.3f}")
print(f"F1 Score (Macro): {f1_macro:.3f}")

# Per-class metrics
print("\nPer-Class Report:")
for i, class_name in enumerate(class_names):
    precision = precision_score(test_labels[:, i], y_pred_binary[:, i])
    recall = recall_score(test_labels[:, i], y_pred_binary[:, i])
    f1 = f1_score(test_labels[:, i], y_pred_binary[:, i])
    
    print(f"{class_name}:")
    print(f"  Precision: {precision:.3f}")
    print(f"  Recall: {recall:.3f}")
    print(f"  F1: {f1:.3f}")

# Label statistics
avg_labels_true = test_labels.sum(axis=1).mean()
avg_labels_pred = y_pred_binary.sum(axis=1).mean()
print(f"\nAverage labels per sample:")
print(f"  True: {avg_labels_true:.2f}")
print(f"  Predicted: {avg_labels_pred:.2f}")
```

---

## 8. Challenges and Solutions

### 8.1 Class Imbalance

**Problem:** Some label combinations rare

**Solution:**
- Weighted loss function
- Focal loss for hard examples
- Oversample rare combinations

```python
# Weighted binary crossentropy
def weighted_binary_crossentropy(class_weights):
    def loss(y_true, y_pred):
        bce = keras.losses.binary_crossentropy(y_true, y_pred)
        weighted_bce = bce * class_weights
        return tf.reduce_mean(weighted_bce)
    return loss

# Calculate class weights
class_counts = train_labels.sum(axis=0)
class_weights = len(train_labels) / (len(class_names) * class_counts)

model.compile(
    optimizer='adam',
    loss=weighted_binary_crossentropy(class_weights),
    metrics=['binary_accuracy']
)
```

### 8.2 Label Correlation

**Problem:** Some deficiencies often co-occur (e.g., N+P)

**Solution:**
- Model learns correlations automatically
- Can add conditional layers if needed

### 8.3 Threshold Selection

**Problem:** What probability threshold to use?

**Solutions:**

**Option 1: Fixed threshold (0.5)**
- Simple, interpretable
- May not be optimal for all classes

**Option 2: Per-class thresholds**
- Optimize F1 score for each class
- More complex but better performance

```python
def find_optimal_thresholds(y_true, y_pred):
    """Find optimal threshold for each class"""
    thresholds = []
    
    for i in range(y_true.shape[1]):
        # Try different thresholds
        best_f1 = 0
        best_threshold = 0.5
        
        for threshold in np.arange(0.3, 0.8, 0.05):
            y_pred_binary = (y_pred[:, i] > threshold).astype(int)
            f1 = f1_score(y_true[:, i], y_pred_binary)
            
            if f1 > best_f1:
                best_f1 = f1
                best_threshold = threshold
        
        thresholds.append(best_threshold)
    
    return np.array(thresholds)

# Find optimal thresholds on validation set
optimal_thresholds = find_optimal_thresholds(valid_labels, valid_predictions)
print(f"Optimal thresholds: {optimal_thresholds}")
```

---

## 9. Implementation Roadmap

### Phase 1: Dataset Preparation (4-6 weeks)
- [ ] Design annotation schema
- [ ] Set up Label Studio for multi-label
- [ ] Create annotation guidelines
- [ ] Recruit and train annotators
- [ ] Annotate 2,000-5,000 images with multiple labels
- [ ] Quality control (>85% inter-annotator agreement)

### Phase 2: Model Development (2-3 weeks)
- [ ] Implement multi-label architecture
- [ ] Configure data generators
- [ ] Set up training pipeline
- [ ] Find optimal hyperparameters
- [ ] Train initial model

### Phase 3: Evaluation (1 week)
- [ ] Evaluate on test set
- [ ] Calculate multi-label metrics
- [ ] Find optimal thresholds
- [ ] Compare to single-label baseline

### Phase 4: Integration (1-2 weeks)
- [ ] Update API endpoints
- [ ] Modify response format
- [ ] Update frontend to display multiple deficiencies
- [ ] A/B test with users

### Phase 5: Deployment (1 week)
- [ ] Deploy model v2.0.0 with multi-label support
- [ ] Monitor performance
- [ ] Collect user feedback
- [ ] Iterate and improve

**Total Timeline:** 8-13 weeks

---

## 10. Success Criteria

**Phase 18.1 Complete When:**

✅ Multi-label dataset created (2,000+ images)  
✅ Model achieves F1 > 85%  
✅ Hamming loss <10%  
✅ Per-class precision/recall >80%  
✅ API updated to return multiple deficiencies  
✅ Frontend displays multiple results  
✅ User testing shows improved accuracy  
✅ Documentation complete

**Expected Impact:**

- **Accuracy:** Better reflect reality (multiple deficiencies common)
- **User satisfaction:** +30-40% (more complete diagnosis)
- **Agronomist validation:** >90% agreement
- **Competitive advantage:** Feature most competitors lack

---

## 11. Cost Estimation

**Annotation:**
- 5,000 images × $0.30 = $1,500
- Quality control: $300
- **Total:** $1,800

**Training:**
- Google Colab Pro: $10/month × 2 months = $20
- Engineer time: 40 hours @ $50/hr = $2,000
- **Total:** $2,020

**Total Phase Cost:** ~$3,820

**ROI:** High (enables more accurate diagnoses, increases user trust)

---

## Next Steps

1. **Pilot Study:** Annotate 500 images to test workflow
2. **Baseline:** Test how often multiple deficiencies co-occur
3. **Go/No-Go Decision:** If >15% of images have multiple deficiencies, proceed
4. **Full Implementation:** Follow roadmap above

**Status:** 📋 Planning complete, ready for pilot study  
**Priority:** MEDIUM (high value but requires significant data work)  
**Recommendation:** Start pilot, collect data organically from production
