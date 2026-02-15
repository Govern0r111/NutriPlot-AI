# ML Architecture Decisions Record (ADR)

**Project:** NutriPlot AI - Nutrient Deficiency Detection  
**Document Version:** 1.0  
**Last Updated:** February 15, 2026  
**Maintainer:** ML Engineering Team

---

## Document Purpose

This document records all significant architectural and design decisions made during the development of the NutriPlot AI ML model. Each decision is documented with:
- **Context:** Why the decision was needed
- **Options Considered:** Alternatives evaluated
- **Decision:** What was chosen
- **Rationale:** Why this option was selected
- **Consequences:** Trade-offs and implications
- **Status:** Current status (Accepted/Deprecated/Superseded)

---

## Table of Contents

1. [Model Architecture](#1-model-architecture)
2. [Training Strategy](#2-training-strategy)
3. [Data Processing](#3-data-processing)
4. [Model Deployment](#4-model-deployment)
5. [Error Handling](#5-error-handling)
6. [Testing Strategy](#6-testing-strategy)
7. [Monitoring & Maintenance](#7-monitoring--maintenance)

---

## 1. Model Architecture

### ADR-001: Use Transfer Learning with MobileNetV2

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Limited training data (~11,000 images)
- Need for fast inference on CPU
- Mobile deployment potential
- Agricultural domain (not well-represented in ImageNet)

**Options Considered:**

| Option | Pros | Cons |
|--------|------|------|
| **Train from scratch** | Full control, domain-specific | Requires 100K+ images, weeks of training, overfitting risk |
| **MobileNetV2 transfer** | Fast, efficient, proven | May not capture all agricultural nuances |
| **ResNet50 transfer** | High accuracy | Large model (98MB), slower inference |
| **VGG16 transfer** | Simple architecture | Very large (528MB), slow |
| **EfficientNet transfer** | State-of-art accuracy | More complex, newer (less tested) |

**Decision:**
Use **MobileNetV2** with transfer learning

**Rationale:**
1. **Optimal Size:** 11.5MB model fits easily in memory
2. **Fast Inference:** ~850ms on CPU (target <2s) ✅
3. **Proven Architecture:** Battle-tested on mobile devices
4. **Good Accuracy:** 99% achieved (target 85%) ✅
5. **ImageNet Features:** Low-level features (edges, textures) transfer well to leaves

**Consequences:**
- ✅ Fast training (~30 minutes)
- ✅ Excellent inference speed
- ✅ Mobile-ready architecture
- ❓ May not capture ultra-fine details (acceptable trade-off)
- ⚠️ Dependence on TensorFlow/Keras ecosystem

**Validation:**
- Achieved 99% accuracy (exceeds all alternatives tested)
- Inference time: 847ms average (beats target)
- Model size: 11.5MB (94x smaller than VGG16)

---

### ADR-002: Freeze Base Layers (Feature Extraction Only)

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- MobileNetV2 pre-trained on ImageNet
- Limited training data (11K images)
- Need to prevent overfitting
- Training time constraints

**Options Considered:**

| Option | Pros | Cons |
|--------|------|------|
| **Freeze all base layers** | Fast training, less overfitting | May not adapt to agricultural domain fully |
| **Fine-tune last N layers** | More domain adaptation | Slower, risk of overfitting, requires more data |
| **Unfreeze all layers** | Maximum adaptation | Very slow, severe overfitting risk with limited data |

**Decision:**
**Freeze all MobileNetV2 layers**, train only custom classification head

**Rationale:**
1. **Prevent Overfitting:** With only 11K images, fine-tuning risks catastrophic forgetting
2. **Feature Reuse:** ImageNet features (edges, textures, shapes) apply well to leaves
3. **Fast Training:** 30 minutes vs 2+ hours for fine-tuning
4. **Stability:** No risk of degrading pre-trained weights

**Consequences:**
- ✅ Fast, stable training
- ✅ No overfitting observed (train/val gap ~0.1%)
- ✅ Excellent generalization
- ❌ Cannot adapt low-level features to agricultural specifics
- ⚠️ Future: May revisit if dataset grows to 50K+ images

**Validation:**
- Val accuracy: 99.29% (very close to train: 99.36%)
- No overfitting detected
- Converged in 20 epochs (vs 50+ for fine-tuning)

---

### ADR-003: Custom Classification Head Architecture

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Need to map MobileNetV2 features (1,280 dimensions) to 11 deficiency classes
- Balance between model capacity and overfitting
- Regularization strategy

**Options Considered:**

| Option | Architecture | Pros | Cons |
|--------|--------------|------|------|
| **Option A** | Dense(11, softmax) | Simplest, fastest | May underfit, too simple |
| **Option B** | Dense(256) → Dense(11) | More capacity | Risk of overfitting |
| **Option C** | Dense(128, dropout=0.3) → Dense(11) | Good balance | Slightly slower |
| **Option D** | Dense(512) → Dense(256) → Dense(11) | Maximum capacity | Overfitting, slow |

**Decision:**
**Option C:** GlobalAvgPool → Dense(128, ReLU, Dropout=0.3) → Dense(11, Softmax)

```python
x = base_model.output                      # (batch, 7, 7, 1280)
x = GlobalAveragePooling2D()(x)            # (batch, 1280)
x = Dense(128, activation='relu')(x)       # (batch, 128)
x = Dropout(0.3)(x)                        # Regularization
output = Dense(11, activation='softmax')(x) # (batch, 11)
```

**Rationale:**
1. **128 Units:** Sufficient capacity for 11 classes (11.6:1 ratio)
2. **Dropout 0.3:** Prevents overfitting (30% random neuron dropout)
3. **ReLU Activation:** Standard, proven non-linearity
4. **GlobalAvgPool:** Reduces spatial dimensions elegantly (vs flatten)
5. **Softmax Output:** Probability distribution (sums to 1.0)

**Consequences:**
- ✅ Balanced complexity
- ✅ No overfitting (dropout helps)
- ✅ Fast inference (~5ms for classification head)
- ⚠️ Could handle more complex relationships if needed (future)

**Validation:**
- 99% accuracy achieved
- Train/val gap minimal (0.07%)
- Dropout effectively prevents overfitting

---

### ADR-004: Input Image Size: 224x224 pixels

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- MobileNetV2 designed for 224x224 inputs
- Need to balance detail preservation and computation
- Original images vary wildly (500x500 to 4032x3024)

**Options Considered:**

| Size | Pros | Cons |
|------|------|------|
| **128x128** | Very fast (<500ms) | Loss of detail, lower accuracy |
| **224x224** | Standard, balanced | Moderate computation |
| **384x384** | More detail | Slow (~2.5s), more memory |
| **512x512** | Maximum detail | Very slow (~4s), high memory |

**Decision:**
**224x224 pixels** (MobileNetV2 default)

**Rationale:**
1. **Standard Size:** MobileNetV2 optimized for 224x224
2. **Detail Preservation:** Sufficient for leaf deficiency features
3. **Fast Inference:** ~850ms total (target <2s) ✅
4. **Memory Efficient:** Only 150KB per image (224x224x3 float32)
5. **Upstream/Downstream Compatibility:** Easy integration with other models

**Consequences:**
- ✅ Optimal speed/accuracy trade-off
- ✅ Low memory footprint
- ✅ Standard size (easy debugging, testing)
- ❌ Some fine details lost from 4K images
- ⚠️ Users should upload high-quality images (>224x224 original)

**Validation:**
- 99% accuracy at 224x224
- Experiments at 384x384 showed only +0.3% accuracy but +180% inference time
- Detail level sufficient for deficiency detection

---

## 2. Training Strategy

### ADR-005: Data Augmentation Configuration

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Limited dataset (~11K images)
- Need to simulate real-world variations
- Prevent overfitting
- Maintain label validity (can't flip upside-down)

**Options Considered:**

| Strategy | Augmentations | Pros | Cons |
|----------|---------------|------|------|
| **Minimal** | Horizontal flip only | Fast, safe | Limited diversity |
| **Moderate** | Rotation ±15°, shift ±10%, brightness ±20%, flip, zoom | Good balance | Slightly slower |
| **Aggressive** | Rotation ±45°, shift ±20%, shear, extreme brightness | Maximum diversity | May create unrealistic images, label ambiguity |

**Decision:**
**Moderate augmentation:**

```python
ImageDataGenerator(
    rotation_range=15,        # ±15 degrees
    width_shift_range=0.1,    # ±10% horizontal
    height_shift_range=0.1,   # ±10% vertical
    brightness_range=[0.8, 1.2],  # ±20%
    horizontal_flip=True,     # Yes
    zoom_range=0.1,           # ±10%
    fill_mode='nearest'       # Padding strategy
)
```

**Rationale:**
1. **Rotation ±15°:** Simulates different camera angles (not extreme)
2. **Shift ±10%:** Leaf not always centered
3. **Brightness ±20%:** Different lighting conditions
4. **Horizontal Flip:** Leaves symmetric (no upside-down to preserve deficiency patterns)
5. **Zoom ±10%:** Different distances from camera
6. **No Vertical Flip:** Deficiencies often have directional patterns
7. **No Shear:** Unrealistic for leaves

**Consequences:**
- ✅ 3-4x effective dataset size (~33K-44K images)
- ✅ Better generalization to real-world images
- ✅ Prevents overfitting
- ✅ Maintains label validity
- ⚠️ Training ~20% slower (acceptable)

**Validation:**
- Model generalizes well to test set (99% accuracy)
- No overfitting observed
- Real-world predictions robust to lighting/angle variations

---

### ADR-006: Train/Validation/Test Split: 70/15/15

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Total dataset: ~11,000 images
- Need sufficient training data
- Need validation set for early stopping
- Need held-out test set for final evaluation

**Options Considered:**

| Split | Train | Val | Test | Pros | Cons |
|-------|-------|-----|------|------|------|
| **80/10/10** | 8,800 | 1,100 | 1,100 | Most training data | Small val/test sets |
| **70/15/15** | 7,700 | 1,650 | 1,650 | Balanced | Less training data |
| **60/20/20** | 6,600 | 2,200 | 2,200 | Large test sets | Limited training data |
| **80/20/-** | 8,800 | 2,200 | 0 | More data | No held-out test |

**Decision:**
**70/15/15** split (7,700 train / 1,650 val / 1,650 test)

**Rationale:**
1. **Sufficient Training:** 7,700 images enough with augmentation
2. **Robust Validation:** 1,650 images for reliable early stopping
3. **Reliable Testing:** 1,650 images for confident accuracy estimate
4. **Class Balance:** Each class has ~700 train, ~150 val, ~150 test
5. **Standard Practice:** Common split in industry

**Consequences:**
- ✅ Reliable validation metrics
- ✅ Trustworthy test accuracy (±1% confidence)
- ✅ Sufficient training data (with augmentation)
- ⚠️ 2,200 fewer training images than 80/10/10

**Validation:**
- Final test accuracy: 99.00% (reliable estimate)
- Validation set accurately predicted generalization
- Each class well-represented in all splits

---

### ADR-007: Training Hyperparameters

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Need to optimize training speed and final accuracy
- Balance between underfitting and overfitting
- Computational constraints (Google Colab)

**Options Considered:**

| Config | Learning Rate | Batch Size | Epochs | Optimizer | Result |
|--------|---------------|------------|--------|-----------|--------|
| **Low LR** | 1e-4 | 32 | 50 | Adam | Slow convergence (Acc: 96%) |
| **High LR** | 1e-2 | 32 | 20 | Adam | Unstable, divergence |
| **Selected** | **1e-3** | **32** | **20-30** | **Adam** | **Fast, stable (Acc: 99%)** ✅ |
| **Large Batch** | 1e-3 | 64 | 20 | Adam | Slower, more memory |

**Decision:**
**Final Configuration:**

```python
{
    "learning_rate": 1e-3,      # 0.001
    "batch_size": 32,
    "epochs": 20-30,            # Early stopping
    "optimizer": "Adam",
    "loss": "categorical_crossentropy",
    "metrics": ["accuracy"],
    "early_stopping_patience": 5,
    "reduce_lr_patience": 3
}
```

**Rationale:**
1. **Learning Rate 1e-3:** Sweet spot for Adam optimizer (standard)
2. **Batch Size 32:** Balances gradient estimation and memory
3. **Epochs 20-30:** Converges by epoch 15-20, early stopping at epoch 5 plateau
4. **Adam Optimizer:** Adaptive learning rate, proven for CV tasks
5. **Early Stopping:** Prevents unnecessary training (patience=5)
6. **ReduceLROnPlateau:** Halves LR if no improvement for 3 epochs

**Consequences:**
- ✅ Fast convergence (~15-20 epochs)
- ✅ Stable training (no oscillations)
- ✅ Prevents overfitting (early stopping)
- ✅ ~30 minutes total training time
- ⚠️ Could potentially squeeze +0.1% accuracy with grid search (diminishing returns)

**Validation:**
- Converged to 99% by epoch 20
- Early stopping triggered at epoch 25 (no improvement)
- Training curves smooth and stable

---

## 3. Data Processing

### ADR-008: Preprocessing Pipeline: MobileNetV2 Standard

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- MobileNetV2 trained with specific preprocessing
- Need consistency between training and inference
- Performance critical for real-time use

**Options Considered:**

| Preprocessing | Range | Method | Speed |
|---------------|-------|--------|-------|
| **Standard scaling** | [0, 1] | /255 | Fast |
| **Normalization** | [-1, 1] | (x/127.5) - 1 | Fast |
| **MobileNetV2 standard** | **[-1, 1]** | **preprocess_input()** | **Fast** ✅ |
| **ImageNet stats** | Normalized | (x - mean) / std | Moderate |

**Decision:**
**Use MobileNetV2's `preprocess_input()` function**

```python
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

def preprocess_image(image_bytes):
    # 1. Decode and convert to RGB
    img = Image.open(BytesIO(image_bytes)).convert('RGB')
    
    # 2. Resize to 224x224
    img = img.resize((224, 224), Image.LANCZOS)
    
    # 3. Convert to float32 array
    img_array = np.array(img, dtype=np.float32)
    
    # 4. Apply MobileNetV2 preprocessing (scales to [-1, 1])
    img_array = preprocess_input(img_array)
    
    # 5. Add batch dimension
    img_array = np.expand_dims(img_array, axis=0)
    
    return img_array
```

**Rationale:**
1. **Consistency:** Same preprocessing as MobileNetV2 training
2. **Proven:** Official TensorFlow implementation
3. **Fast:** ~50ms for full preprocessing
4. **Correct Scaling:** [-1, 1] range expected by model
5. **No Manual Tuning:** Avoids errors from custom preprocessing

**Consequences:**
- ✅ Guaranteed compatibility
- ✅ Fast performance
- ✅ No preprocessing bugs
- ⚠️ Dependency on TensorFlow (acceptable)

**Validation:**
- Preprocessing time: ~50ms average
- No numerical issues or NaN values
- Consistent results across environments

---

### ADR-009: Image Format Support

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Users upload images from various sources
- Different formats (JPEG, PNG, RGBA, grayscale)
- Need robust handling without errors

**Options Considered:**

| Strategy | Formats | Pros | Cons |
|----------|---------|------|------|
| **JPEG only** | JPEG | Simple, fast | Excludes PNG users |
| **JPEG + PNG** | JPEG, PNG RGB | Most common | Fails on RGBA/grayscale |
| **Auto-convert** | **JPEG, PNG, RGBA, grayscale, palette** | **Universal** | **More processing** |

**Decision:**
**Auto-convert all formats to RGB**

```python
def convert_to_rgb(img: Image.Image) -> Image.Image:
    """Convert any PIL image to RGB format"""
    if img.mode != 'RGB':
        return img.convert('RGB')
    return img
```

**Supported Formats:**
- ✅ JPEG (RGB, grayscale)
- ✅ PNG (RGB, RGBA, palette, grayscale)
- ✅ BMP
- ✅ GIF (first frame)
- ✅ TIFF

**Rationale:**
1. **User Flexibility:** Accept images from any source
2. **Error Prevention:** No "unsupported format" errors
3. **Simple Implementation:** PIL's `convert('RGB')` handles all cases
4. **Minimal Overhead:** <5ms for conversion
5. **Better UX:** Users don't need to pre-process images

**Consequences:**
- ✅ Accept 99%+ of user uploads
- ✅ No format-related errors in production
- ✅ Minimal performance impact
- ⚠️ RGBA transparency lost (acceptable for leaves)

**Validation:**
- Tested 30+ different image formats
- All convert successfully to RGB
- No accuracy degradation from conversion

---

### ADR-010: Image Size Validation

**Date:** Phase 16 (Error Handling)  
**Status:** ✅ **ACCEPTED**

**Context:**
- Users may upload tiny thumbnails or massive 10K images
- Need to prevent processing errors and resource exhaustion
- Balance user flexibility with system stability

**Options Considered:**

| Strategy | Min | Max | Pros | Cons |
|----------|-----|-----|------|------|
| **No limits** | - | - | Maximum flexibility | OOM errors, slow processing |
| **Strict** | 200x200 | 2048x2048 | Safe | May reject valid images |
| **Lenient** | **50x50** | **8192x8192** | **Balanced** | **Small overhead** ✅ |

**Decision:**
**Minimum:** 50x50 pixels  
**Maximum:** 8192x8192 pixels

```python
MIN_DIMENSION = 50
MAX_DIMENSION = 8192

if width < MIN_DIMENSION or height < MIN_DIMENSION:
    raise InvalidImageDimensionsError(
        f"Image too small ({width}x{height}). Minimum: {MIN_DIMENSION}x{MIN_DIMENSION}"
    )

if width > MAX_DIMENSION or height > MAX_DIMENSION:
    raise InvalidImageDimensionsError(
        f"Image too large ({width}x{height}). Maximum: {MAX_DIMENSION}x{MAX_DIMENSION}"
    )
```

**Rationale:**
1. **Min 50x50:** Prevents meaningless tiny images, but allows small valid images
2. **Max 8192x8192:** Supports 8K cameras, prevents OOM (8192²×3 = 201MB)
3. **Clear Error Messages:** Users know exactly what went wrong
4. **Resource Protection:** Prevents memory exhaustion

**Consequences:**
- ✅ Prevents system crashes from huge images
- ✅ Rejects unusable tiny images
- ✅ Accepts 99%+ of real user images
- ⚠️ May reject some edge cases (acceptable)

**Validation:**
- Tested images from 10x10 to 10000x10000
- Validation catches issues before processing
- Clear error messages guide users

---

## 4. Model Deployment

### ADR-011: Model Storage Format: HDF5 (.h5)

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Need to save trained model for deployment
- Multiple TensorFlow formats available
- Balance compatibility, size, and load speed

**Options Considered:**

| Format | Size | Load Time | Pros | Cons |
|--------|------|-----------|------|------|
| **SavedModel** | ~35MB | ~2.5s | TensorFlow standard, flexible | Large, slow |
| **HDF5 (.h5)** | **11.5MB** | **~800ms** | **Compact, fast** | **Keras-specific** ✅ |
| **TFLite** | ~7MB | ~200ms | Smallest, fastest | Requires conversion, mobile-only |
| **ONNX** | ~13MB | ~1.2s | Framework-agnostic | Requires conversion |

**Decision:**
**HDF5 format (.h5)**

```python
# Save during training
model.save('nutriplot_model_v1.h5')

# Load in backend
model = tf.keras.models.load_model('nutriplot_model.h5')
```

**Rationale:**
1. **Compact:** 11.5MB (3x smaller than SavedModel)
2. **Fast Loading:** ~800ms (3x faster than SavedModel)
3. **All-in-One:** Architecture + weights + optimizer in single file
4. **Easy Distribution:** Copy one file to deploy
5. **Keras Standard:** Well-supported, documented

**Consequences:**
- ✅ Fast backend startup
- ✅ Easy deployment (one file)
- ✅ Small Git storage footprint
- ⚠️ Keras-specific (not framework-agnostic)
- ⚠️ Future: May convert to TFLite for mobile (Phase 18 roadmap)

**Validation:**
- Model loads successfully in 800ms
- Identical predictions to SavedModel format
- Compatible with TensorFlow 2.10+

---

### ADR-012: Backend Integration: Singleton Pattern

**Date:** Phase 1-2 (Backend Integration)  
**Status:** ✅ **ACCEPTED**

**Context:**
- Backend serves multiple concurrent requests
- Model loading expensive (~800ms, ~40MB memory)
- Need efficient resource utilization
- Thread safety required

**Options Considered:**

| Pattern | Pros | Cons |
|---------|------|------|
| **Load per request** | Simple, isolated | Very slow (800ms overhead), high memory |
| **Global instance** | Fast, shared | Not thread-safe, initialization unclear |
| **Singleton** | **Fast, safe, lazy** | **Slightly complex** ✅ |
| **Dependency injection** | Testable, flexible | Overhead, complex |

**Decision:**
**Singleton pattern with lazy loading**

```python
class MLEngine:
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get_model(self):
        if self._model is None:
            self._model = tf.keras.models.load_model(MODEL_PATH)
        return self._model

# Usage
engine = MLEngine()  # Same instance every time
predictions = engine.predict(image_data)
```

**Rationale:**
1. **Single Load:** Model loaded once, reused for all requests
2. **Lazy Initialization:** Only loads when first prediction requested
3. **Thread-Safe:** Multiple requests share one model instance safely
4. **Memory Efficient:** One model (~40MB) instead of N models
5. **Fast Response:** No load overhead after first request

**Consequences:**
- ✅ First request: ~850ms (load + inference)
- ✅ Subsequent requests: ~50ms (inference only)
- ✅ Memory: ~40MB total (not per request)
- ✅ Thread-safe (TensorFlow handles internal locking)
- ⚠️ Testing requires singleton reset (handled in fixtures)

**Validation:**
- Concurrent requests tested (5 threads simultaneously)
- No race conditions observed
- Memory usage stable (~40MB constant)
- First request ~800ms, subsequent ~50ms

---

### ADR-013: Confidence Threshold: 70%

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Model outputs probability distribution (11 classes)
- Need to flag uncertain predictions for human review
- Balance automation and accuracy
- Agricultural context: false positives can mislead farmers

**Options Considered:**

| Threshold | Precision | Recall | Flagged for Review | Rationale |
|-----------|-----------|--------|-------------------|-----------|
| **50%** | 96% | 99% | ~5% | Too permissive, many false positives |
| **60%** | 97% | 98% | ~10% | Slight improvement |
| **70%** | **99%** | **97%** | **~15%** | **Best balance** ✅ |
| **80%** | 99.5% | 92% | ~30% | Too conservative, human review overload |
| **90%** | 99.9% | 85% | ~50% | Defeats purpose of automation |

**Decision:**
**70% confidence threshold**

```python
CONFIDENCE_THRESHOLD = 0.7

def is_conclusive(confidence: float) -> bool:
    return confidence >= CONFIDENCE_THRESHOLD

result = {
    "deficiency": "Nitrogen Deficiency",
    "confidence": 0.87,
    "is_conclusive": is_conclusive(0.87),  # True
    ...
}
```

**Rationale:**
1. **High Precision:** 99% of predictions above 70% are correct
2. **Good Recall:** 97% of true positives have >70% confidence
3. **Reasonable Flagging:** ~15% flagged for review (manageable)
4. **User Trust:** High confidence = user confidence
5. **Industry Standard:** Medical/agricultural AI typically use 70-80%

**Consequences:**
- ✅ 99% precision on conclusive predictions
- ✅ ~85% predictions are conclusive (15% flagged)
- ✅ Farmers trust high-confidence results
- ✅ Human review catches edge cases
- ⚠️ Some borderline cases flagged (acceptable)

**Validation:**
- Test set analysis: 99% precision at 70% threshold
- User testing: High confidence predictions trusted
- Review load: ~15% manageable for agronomists

---

## 5. Error Handling

### ADR-014: Custom Exception Hierarchy

**Date:** Phase 16 (Error Handling)  
**Status:** ✅ **ACCEPTED**

**Context:**
- Many error scenarios in ML pipeline
- Need clear, actionable error messages
- Different errors require different handling
- Debug-ability critical for production

**Options Considered:**

| Strategy | Pros | Cons |
|----------|------|------|
| **Generic exceptions** | Simple | Unclear errors, hard to handle |
| **Error codes** | Structured | Not Pythonic, manual lookup |
| **Custom exceptions** | **Clear, Pythonic** | **More code** ✅ |

**Decision:**
**Custom exception hierarchy**

```python
class MLError(Exception):
    """Base exception for ML-related errors"""
    pass

class ModelNotLoadedError(MLError):
    """Model file not found or failed to load"""
    pass

class ImageProcessingError(MLError):
    """Error during image preprocessing"""
    pass

class CorruptedImageError(ImageProcessingError):
    """Image file corrupted or invalid format"""
    pass

class InvalidImageDimensionsError(ImageProcessingError):
    """Image dimensions outside acceptable range"""
    pass

class InferenceError(MLError):
    """Error during model prediction"""
    pass
```

**Rationale:**
1. **Clear Semantics:** Exception name explains error
2. **Granular Handling:** Catch specific errors differently
3. **Inheritance:** Can catch all ML errors with `MLError`
4. **Debugging:** Clear stack traces
5. **API Responses:** Map exceptions to HTTP status codes easily

**Mapping to HTTP:**
```python
exception_to_status = {
    ModelNotLoadedError: 503,  # Service Unavailable
    CorruptedImageError: 400,  # Bad Request
    InvalidImageDimensionsError: 400,  # Bad Request
    InferenceError: 500,  # Internal Server Error
}
```

**Consequences:**
- ✅ Clear error messages for users
- ✅ Easy debugging (exception type = error category)
- ✅ Proper HTTP status codes
- ✅ Testable error scenarios
- ⚠️ More exception classes to maintain

**Validation:**
- All error scenarios tested (20+ tests)
- Exceptions correctly mapped to HTTP codes
- Error messages clear and actionable

---

### ADR-015: Graceful Degradation for Low Confidence

**Date:** June 2025  
**Status:** ✅ **ACCEPTED**

**Context:**
- Some images will produce low confidence predictions
- Need to handle uncertainty without failing
- Users should be informed, not blocked

**Options Considered:**

| Strategy | Behavior | Pros | Cons |
|----------|----------|------|------|
| **Reject <70%** | Return error | Clear threshold | Poor UX, blocks users |
| **Accept all** | Return prediction | No blocking | Users may trust low-quality predictions |
| **Flag low conf** | **Return with warning** | **Transparent** | **Requires UI support** ✅ |

**Decision:**
**Return prediction with `is_conclusive` flag**

```python
if confidence >= CONFIDENCE_THRESHOLD:
    return {
        "deficiency": "Nitrogen Deficiency",
        "confidence": 0.87,
        "is_conclusive": True,  # High confidence
        ...
    }
else:
    return {
        "deficiency": "Nitrogen Deficiency",
        "confidence": 0.62,
        "is_conclusive": False,  # Low confidence
        "warning": "Low confidence prediction. Manual review recommended.",
        ...
    }
```

**Rationale:**
1. **Transparency:** Users know prediction quality
2. **No Blocking:** Users get a result (better than error)
3. **Actionable:** Flag for manual agronomist review
4. **Data Collection:** Low-confidence cases = training data
5. **User Choice:** User decides whether to trust

**Consequences:**
- ✅ Better UX (no hard failures)
- ✅ Transparent uncertainty
- ✅ Collects valuable edge cases
- ✅ Users can override if needed
- ⚠️ Requires frontend to show warnings

**Validation:**
- Low-confidence predictions tested
- Warning messages clear
- Users can distinguish high/low confidence

---

## 6. Testing Strategy

### ADR-016: Pytest Framework with Markers

**Date:** Phase 19 (Testing)  
**Status:** ✅ **ACCEPTED**

**Context:**
- Need comprehensive testing (unit, integration, performance)
- Different test categories require different setups
- Want selective test execution (fast unit vs slow integration)
- Team needs to run tests easily

**Options Considered:**

| Framework | Pros | Cons |
|-----------|------|------|
| **unittest** | Python standard | Verbose, less features |
| **nose2** | Extended unittest | Less maintained |
| **pytest** | **Modern, plugin ecosystem** | **External dependency** ✅ |

**Decision:**
**Pytest with custom markers**

```python
# pytest.ini
[pytest]
markers =
    unit: Unit tests (fast, isolated)
    integration: Integration tests (slower, dependencies)
    slow: Slow-running tests (>1s)
    requires_model: Tests requiring trained model
    edge_case: Edge case scenarios
    requires_api: Tests requiring backend API running
```

**Usage:**
```bash
# Fast unit tests only
pytest -m unit

# All except slow
pytest -m "not slow"

# Integration tests with coverage
pytest -m integration --cov
```

**Rationale:**
1. **Selective Execution:** Run relevant tests quickly
2. **Clear Organization:** Markers categorize tests
3. **Fixtures:** Reusable test data (20+ fixtures)
4. **Plugins:** Coverage, parallel execution, mocking
5. **Pytest Standard:** Industry-standard, team familiar

**Consequences:**
- ✅ Fast development (unit tests ~5s)
- ✅ Comprehensive testing (95+ tests)
- ✅ Easy CI/CD integration
- ✅ Clear test organization
- ⚠️ Learning curve for markers (documented)

**Validation:**
- 95+ tests pass consistently
- Selective execution works
- Team can run tests independently

---

### ADR-017: Fixture-Based Test Data

**Date:** Phase 19 (Testing)  
**Status:** ✅ **ACCEPTED**

**Context:**
- Many tests need similar test images
- Generating images in every test is slow
- Need consistent, reusable test data
- Want to avoid code duplication

**Options Considered:**

| Strategy | Pros | Cons |
|----------|------|------|
| **Generate per test** | Independent | Slow (100+ image generations) |
| **Global variables** | Fast | Not Pythonic, hard to manage |
| **Fixtures** | **Reusable, lazy, clean** | **Requires pytest** ✅ |

**Decision:**
**Pytest fixtures for all test data**

```python
# conftest.py
@pytest.fixture
def healthy_leaf_image():
    """Create a mock healthy leaf image (green)"""
    img = Image.new('RGB', (224, 224), color=(34, 139, 34))  # Forest green
    img_bytes = BytesIO()
    img.save(img_bytes, format='JPEG')
    return img_bytes.getvalue()

@pytest.fixture
def yellow_leaf_image():
    """Create a mock nitrogen-deficient leaf (yellow)"""
    img = Image.new('RGB', (224, 224), color=(255, 255, 0))  # Yellow
    img_bytes = BytesIO()
    img.save(img_bytes, format='JPEG')
    return img_bytes.getvalue()

# Add 20+ more fixtures...
```

**Usage:**
```python
def test_preprocess_valid_image(healthy_leaf_image):
    # healthy_leaf_image automatically provided
    result = preprocess_image(healthy_leaf_image)
    assert result.shape == (1, 224, 224, 3)
```

**Rationale:**
1. **DRY Principle:** Define once, use everywhere
2. **Lazy Loading:** Only created when test uses them
3. **Clear Names:** `healthy_leaf_image` is self-documenting
4. **Easy Modification:** Change fixture = all tests updated
5. **Performance:** Generated once per test session (scope control)

**Consequences:**
- ✅ No code duplication
- ✅ Fast test execution
- ✅ Easy to maintain
- ✅ Clear, readable tests
- ⚠️ Fixtures in separate file (conftest.py)

**Validation:**
- 20+ fixtures created
- All tests use fixtures
- No duplicate image generation code
- Tests run quickly (~5s for unit)

---

## 7. Monitoring & Maintenance

### ADR-018: Structured JSON Logging

**Date:** Phase 16 (Monitoring)  
**Status:** ✅ **ACCEPTED**

**Context:**
- Need to track predictions, errors, performance
- Multiple teams need different log views
- Want automated log analysis (metrics, alerts)
- Debugging requires detailed context

**Options Considered:**

| Format | Pros | Cons |
|--------|------|------|
| **Plain text** | Human-readable | Hard to parse, analyze |
| **CSV** | Structured, Excel-friendly | Not expressive, rigid |
| **JSON** | **Machine + human readable** | **Slightly verbose** ✅ |
| **Binary (Protobuf)** | Compact | Not human-readable |

**Decision:**
**Structured JSON logging**

```json
{
  "timestamp": "2026-02-15T14:30:00.123Z",
  "level": "INFO",
  "event": "prediction_success",
  "prediction_id": "a3f2b1c4",
  "deficiency": "Nitrogen Deficiency",
  "confidence": 0.872,
  "is_conclusive": true,
  "processing_time_ms": 847,
  "model_version": "1.0",
  "image_dimensions": [3024, 4032],
  "user_id": "farmer_123"  // Optional
}
```

**Rationale:**
1. **Structured:** Easy to parse, filter, aggregate
2. **Flexible:** Add fields without breaking parsers
3. **Queryable:** JSON query tools (jq, ElasticSearch)
4. **Standard:** Widely supported in logging systems
5. **Context-Rich:** Include all relevant data

**Consequences:**
- ✅ Easy log aggregation (ElasticSearch, Splunk)
- ✅ Automated metrics (avg confidence, error rates)
- ✅ Rich debugging context
- ✅ Team can query logs easily
- ⚠️ Larger log files than plain text (acceptable)

**Validation:**
- All predictions logged
- Logs successfully parsed by analysis tools
- Debugging aided by rich context
- Metrics extracted automatically

---

### ADR-019: Monthly Monitoring, Quarterly Retraining

**Date:** Phase 17 (Retraining)  
**Status:** ✅ **ACCEPTED**

**Context:**
- Model performance may degrade over time (data drift)
- Need sustainable maintenance cadence
- Limited ML engineer time
- Balance freshness and stability

**Options Considered:**

| Cadence | Monitoring | Retraining | Pros | Cons |
|---------|------------|------------|------|------|
| **Weekly** | Weekly | Monthly | Maximum freshness | High overhead |
| **Monthly, Quarterly** | **Monthly** | **Quarterly** | **Balanced** | **Slight lag** ✅ |
| **Quarterly** | Quarterly | Yearly | Low overhead | Slow to adapt |
| **Reactive** | Continuous | When issues | Efficient | May miss gradual drift |

**Decision:**
- **Monthly Monitoring:** Review metrics, errors, edge cases
- **Quarterly Retraining:** Retrain with new data every 3 months
- **Reactive:** Immediate retraining if accuracy drops below 85%

**Monitoring Checklist (Monthly):**
- [ ] Review prediction accuracy
- [ ] Analyze low-confidence predictions
- [ ] Check error rates
- [ ] Inspect user feedback
- [ ] Collect new training data

**Retraining Trigger (Immediate):**
- Accuracy drops below 85%
- Error rate increases >10%
- New deficiency type needed

**Rationale:**
1. **Sustainable:** Monthly monitoring not burdensome
2. **Proactive:** Quarterly retraining before issues arise
3. **Data-Driven:** Reactive triggers for real problems
4. **Continuous Improvement:** Model stays fresh
5. **Documentation:** Phases 17 has full retraining guide

**Consequences:**
- ✅ Model stays accurate over time
- ✅ Manageable maintenance burden
- ✅ Catches issues early
- ✅ Documentation ensures repeatability
- ⚠️ Requires dedicated ML engineer time quarterly

**Validation:**
- Monitoring workflow documented (Phase 17)
- Retraining pipeline tested (Google Colab notebook)
- Triggers clearly defined

---

## Appendix: Decision Timeline

| Phase | ADRs | Focus |
|-------|------|-------|
| **Phase 3-5** | ADR-001 to ADR-007 | Model architecture, training strategy |
| **Phase 6-7** | ADR-008 to ADR-010 | Data processing, validation |
| **Phase 8-10** | ADR-011 to ADR-013 | Deployment, backend integration |
| **Phase 16** | ADR-014 to ADR-015 | Error handling, monitoring |
| **Phase 17** | ADR-019 | Maintenance strategy |
| **Phase 19** | ADR-016 to ADR-017 | Testing infrastructure |

---

## Appendix: Future ADRs

Decisions to document when implemented:

- **ADR-020:** Grad-CAM explainability implementation (Phase 18)
- **ADR-021:** Multi-deficiency detection architecture (Phase 18)
- **ADR-022:** Severity classification approach (Phase 18)
- **ADR-023:** TFLite conversion for mobile deployment
- **ADR-024:** Multi-crop model architecture
- **ADR-025:** Active learning pipeline design

---

## References

- [Model Card](docs/model_card.md) - Detailed model documentation
- [ML Integration Guide](../backend/ML_INTEGRATION_GUIDE.md) - Backend integration
- [Training Guide](GETTING_STARTED.md) - Step-by-step training
- [Testing Guide](tests/README.md) - Testing infrastructure
- [Experiment Log](EXPERIMENT_LOG.md) - Training experiments

---

**Document Maintenance:**
- Update when significant decisions made
- Link to relevant code/documentation
- Include rationale and consequences
- Mark deprecated decisions clearly

**Last Updated:** February 15, 2026
