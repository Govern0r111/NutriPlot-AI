# Grad-CAM Explainable AI Implementation - Phase 18.3

**Purpose:** Add visual explanations to model predictions showing which parts of the leaf image influenced the classification decision.

**Date:** February 15, 2026  
**Model Version:** v1.0.0  
**Status:** Implementation Ready

---

## 1. What is Grad-CAM?

**Gradient-weighted Class Activation Mapping (Grad-CAM)** is a technique that produces visual explanations for decisions from CNN-based models.

### How it Works:

1. **Forward pass:** Run image through model, get prediction
2. **Backward pass:** Calculate gradients of target class w.r.t. last conv layer
3. **Weight importance:** Use gradients to weight the activation maps
4. **Generate heatmap:** Create weighted combination of activations
5. **Overlay on image:** Superimpose heatmap on original image

### Why It's Useful:

- ✅ **Trust:** Users see what the model "sees"
- ✅ **Debugging:** Identify if model focuses on wrong features
- ✅ **Education:** Help farmers understand deficiency symptoms
- ✅ **Validation:** Verify model looks at leaves, not background

---

## 2. Implementation

### 2.1 Grad-CAM Function

**File:** `backend/services/gradcam.py`

```python
"""
Grad-CAM implementation for NutriPlot AI model explainability
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
import cv2
from PIL import Image


class GradCAM:
    """
    Generate Grad-CAM heatmaps for model predictions
    """
    
    def __init__(self, model, layer_name=None):
        """
        Initialize Grad-CAM
        
        Args:
            model: Keras model
            layer_name: Name of last conv layer (auto-detected if None)
        """
        self.model = model
        
        # Auto-detect last convolutional layer if not specified
        if layer_name is None:
            layer_name = self._find_last_conv_layer()
        
        self.layer_name = layer_name
        
        # Create grad model
        self.grad_model = keras.Model(
            inputs=model.input,
            outputs=[
                model.get_layer(layer_name).output,  # Conv layer output
                model.output  # Final prediction
            ]
        )
    
    def _find_last_conv_layer(self):
        """
        Find the last convolutional layer in the model
        
        For MobileNetV2: 'out_relu' or 'Conv_1'
        """
        for layer in reversed(self.model.layers):
            # Check if layer is convolutional
            if isinstance(layer, keras.layers.Conv2D):
                return layer.name
            # For MobileNetV2, look for specific layer
            if 'Conv_1' in layer.name or 'out_relu' in layer.name:
                return layer.name
        
        # Default for MobileNetV2
        return 'out_relu'
    
    def generate_heatmap(self, image, class_index=None, alpha=0.4):
        """
        Generate Grad-CAM heatmap for an image
        
        Args:
            image: Preprocessed image (1, 224, 224, 3)
            class_index: Target class (None = predicted class)
            alpha: Heatmap transparency (0-1)
        
        Returns:
            heatmap: Grad-CAM heatmap (224, 224, 3)
            overlay: Heatmap overlaid on original (224, 224, 3)
            prediction: Model prediction probabilities
        """
        # Get conv layer output and predictions
        with tf.GradientTape() as tape:
            conv_outputs, predictions = self.grad_model(image)
            
            # Use predicted class if not specified
            if class_index is None:
                class_index = tf.argmax(predictions[0])
            
            # Get output for target class
            class_output = predictions[:, class_index]
        
        # Calculate gradients of target class w.r.t. conv layer
        grads = tape.gradient(class_output, conv_outputs)
        
        # Global average pooling of gradients (importance weights)
        pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
        
        # Weight the conv outputs by the gradients
        conv_outputs = conv_outputs[0]
        pooled_grads = pooled_grads.numpy()
        conv_outputs = conv_outputs.numpy()
        
        for i in range(pooled_grads.shape[0]):
            conv_outputs[:, :, i] *= pooled_grads[i]
        
        # Average across all filters to get heatmap
        heatmap = np.mean(conv_outputs, axis=-1)
        
        # Normalize heatmap to 0-1
        heatmap = np.maximum(heatmap, 0)  # ReLU
        if heatmap.max() > 0:
            heatmap /= heatmap.max()
        
        # Resize heatmap to image size (224x224)
        heatmap = cv2.resize(heatmap, (224, 224))
        
        # Convert to RGB heatmap
        heatmap_rgb = cv2.applyColorMap(
            np.uint8(255 * heatmap), 
            cv2.COLORMAP_JET
        )
        heatmap_rgb = cv2.cvtColor(heatmap_rgb, cv2.COLOR_BGR2RGB)
        
        # Create overlay
        # Denormalize image (assuming it was normalized to 0-1)
        original_image = image[0] * 255
        original_image = original_image.astype(np.uint8)
        
        # Blend heatmap with original image
        overlay = cv2.addWeighted(
            original_image, 
            1 - alpha,  # Original image weight
            heatmap_rgb, 
            alpha,  # Heatmap weight
            0
        )
        
        return heatmap_rgb, overlay, predictions.numpy()
    
    def explain_prediction(self, image_bytes, class_names):
        """
        Generate explanation for a prediction
        
        Args:
            image_bytes: Raw image bytes
            class_names: List of class names
        
        Returns:
            dict with explanation, heatmap, overlay, prediction
        """
        from services.ml_engine import preprocess_image
        
        # Preprocess image
        preprocessed = preprocess_image(image_bytes)
        
        # Generate heatmap
        heatmap, overlay, predictions = self.generate_heatmap(preprocessed)
        
        # Get predicted class
        predicted_idx = np.argmax(predictions[0])
        predicted_class = class_names[predicted_idx]
        confidence = predictions[0][predicted_idx]
        
        # Find focus regions (top 20% of heatmap)
        threshold = np.percentile(heatmap[:, :, 0] / 255.0, 80)
        focus_mask = (heatmap[:, :, 0] / 255.0) > threshold
        
        # Calculate focus percentage
        focus_percentage = np.sum(focus_mask) / focus_mask.size * 100
        
        explanation = {
            'predicted_class': predicted_class,
            'confidence': float(confidence),
            'focus_areas': {
                'percentage': float(focus_percentage),
                'description': self._describe_focus(focus_percentage)
            },
            'explanation_text': self._generate_explanation(
                predicted_class, 
                confidence, 
                focus_percentage
            )
        }
        
        return {
            'explanation': explanation,
            'heatmap': heatmap,
            'overlay': overlay,
            'predictions': predictions[0].tolist()
        }
    
    def _describe_focus(self, percentage):
        """Generate description of focus area"""
        if percentage > 30:
            return "Model focused on large area of the leaf"
        elif percentage > 15:
            return "Model focused on moderate area of the leaf"
        else:
            return "Model focused on specific regions of the leaf"
    
    def _generate_explanation(self, predicted_class, confidence, focus_pct):
        """Generate human-readable explanation"""
        confidence_text = "high" if confidence > 0.8 else "moderate" if confidence > 0.6 else "low"
        
        explanation = f"The model predicts {predicted_class} with {confidence_text} confidence ({confidence:.1%}). "
        
        if focus_pct > 30:
            explanation += "The highlighted regions show widespread symptoms across the leaf, "
        elif focus_pct > 15:
            explanation += "The highlighted regions show symptoms in multiple areas, "
        else:
            explanation += "The highlighted regions show localized symptoms, "
        
        explanation += "which the model used to make this diagnosis."
        
        return explanation


# Singleton instance
_gradcam_instance = None

def get_gradcam(model):
    """Get or create GradCAM instance"""
    global _gradcam_instance
    if _gradcam_instance is None:
        _gradcam_instance = GradCAM(model)
    return _gradcam_instance
```

### 2.2 Integration with ML Engine

**File:** `backend/services/ml_engine.py`

Add method to existing `MLEngine` class:

```python
def explain_prediction(self, image_bytes):
    """
    Generate visual explanation for prediction using Grad-CAM
    
    Args:
        image_bytes: Raw image bytes
    
    Returns:
        dict: Explanation with heatmap and overlay images
    """
    if not self.model_loaded:
        raise ModelNotLoadedError("Model must be loaded before generating explanations")
    
    from services.gradcam import get_gradcam
    
    # Get GradCAM instance
    gradcam = get_gradcam(self.model)
    
    # Generate explanation
    result = gradcam.explain_prediction(image_bytes, self.class_names)
    
    logger.info(f"Generated Grad-CAM explanation for prediction: {result['explanation']['predicted_class']}")
    
    return result


def get_ml_engine_with_gradcam():
    """Get ML engine instance with Grad-CAM support"""
    engine = get_ml_engine()
    if engine.model_loaded:
        from services.gradcam import get_gradcam
        get_gradcam(engine.model)  # Initialize Grad-CAM
    return engine
```

### 2.3 API Endpoint

**File:** `backend/routes/ml.py`

Add new endpoint:

```python
@router.post("/explain")
async def explain_prediction(file: UploadFile = File(...)):
    """
    Generate visual explanation for prediction using Grad-CAM
    
    Returns prediction with heatmap overlay showing which parts
    of the image influenced the decision.
    """
    try:
        # Read image
        image_bytes = await file.read()
        
        # Get ML engine
        from services.ml_engine import get_ml_engine
        engine = get_ml_engine()
        
        # Generate explanation
        result = engine.explain_prediction(image_bytes)
        
        # Convert images to base64 for JSON response
        import base64
        from PIL import Image
        import io
        
        def image_to_base64(img_array):
            """Convert numpy array to base64 string"""
            img = Image.fromarray(img_array.astype('uint8'))
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            return base64.b64encode(buffer.getvalue()).decode()
        
        response = {
            'explanation': result['explanation'],
            'heatmap_base64': image_to_base64(result['heatmap']),
            'overlay_base64': image_to_base64(result['overlay']),
            'all_predictions': result['predictions']
        }
        
        return response
        
    except Exception as e:
        logger.error(f"Explanation generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Explanation failed: {str(e)}")
```

---

## 3. Frontend Integration

### 3.1 Display Grad-CAM Overlay

**Component:** `frontend/src/components/GradCAMViewer.jsx`

```jsx
import React, { useState } from 'react';

export function GradCAMViewer({ image, onExplain }) {
  const [explanation, setExplanation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showOverlay, setShowOverlay] = useState(true);

  const handleExplain = async () => {
    setLoading(true);
    try {
      const result = await onExplain(image);
      setExplanation(result);
    } catch (error) {
      console.error('Failed to generate explanation:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="gradcam-viewer">
      <div className="controls">
        <button onClick={handleExplain} disabled={loading}>
          {loading ? 'Generating...' : '🔍 Explain Prediction'}
        </button>
        
        {explanation && (
          <label className="toggle">
            <input
              type="checkbox"
              checked={showOverlay}
              onChange={(e) => setShowOverlay(e.target.checked)}
            />
            Show Heatmap Overlay
          </label>
        )}
      </div>

      {explanation && (
        <div className="explanation-container">
          {/* Visual Explanation */}
          <div className="visualization">
            <img
              src={showOverlay 
                ? `data:image/png;base64,${explanation.overlay_base64}`
                : `data:image/png;base64,${explanation.heatmap_base64}`
              }
              alt="Grad-CAM visualization"
              className="gradcam-image"
            />
            <div className="legend">
              <div className="legend-item">
                <div className="color-box" style={{background: 'linear-gradient(to right, blue, cyan, yellow, red)'}}></div>
                <span>Blue = Low importance, Red = High importance</span>
              </div>
            </div>
          </div>

          {/* Text Explanation */}
          <div className="explanation-text">
            <h3>Explanation</h3>
            <p className="prediction-info">
              <strong>Prediction:</strong> {explanation.explanation.predicted_class}
              <br />
              <strong>Confidence:</strong> {(explanation.explanation.confidence * 100).toFixed(1)}%
            </p>
            <p className="explanation-description">
              {explanation.explanation.explanation_text}
            </p>
            <div className="focus-info">
              <strong>Focus Areas:</strong> {explanation.explanation.focus_areas.description}
              <br />
              <small>({explanation.explanation.focus_areas.percentage.toFixed(1)}% of image)</small>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
```

### 3.2 CSS Styling

```css
.gradcam-viewer {
  margin-top: 20px;
  padding: 20px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  background: #f9f9f9;
}

.controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.controls button {
  padding: 10px 20px;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
}

.controls button:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.explanation-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.gradcam-image {
  width: 100%;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.legend {
  margin-top: 10px;
}

.color-box {
  height: 20px;
  border-radius: 4px;
  margin-bottom: 5px;
}

.explanation-text {
  padding: 15px;
  background: white;
  border-radius: 8px;
}

.explanation-text h3 {
  margin-top: 0;
  color: #333;
}

.prediction-info {
  padding: 10px;
  background: #e3f2fd;
  border-radius: 4px;
  margin: 10px 0;
}

.focus-info {
  margin-top: 15px;
  padding: 10px;
  background: #fff3e0;
  border-radius: 4px;
}
```

---

## 4. Testing

### 4.1 Unit Tests

**File:** `backend/test_gradcam.py`

```python
"""
Tests for Grad-CAM implementation
"""

import pytest
import numpy as np
from PIL import Image
import io

def create_test_image(size=(224, 224)):
    """Create test RGB image"""
    img = Image.new('RGB', size, color='green')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    return img_bytes.read()


def test_gradcam_initialization():
    """Test Grad-CAM initialization"""
    from services.ml_engine import get_ml_engine
    from services.gradcam import GradCAM
    
    engine = get_ml_engine()
    if not engine.model_loaded:
        engine.load_model()
    
    gradcam = GradCAM(engine.model)
    
    assert gradcam.model is not None
    assert gradcam.layer_name is not None
    print(f"✓ Using layer: {gradcam.layer_name}")


def test_heatmap_generation():
    """Test heatmap generation"""
    from services.ml_engine import get_ml_engine, preprocess_image
    from services.gradcam import GradCAM
    
    engine = get_ml_engine()
    if not engine.model_loaded:
        engine.load_model()
    
    gradcam = GradCAM(engine.model)
    
    # Create test image
    image_bytes = create_test_image()
    preprocessed = preprocess_image(image_bytes)
    
    # Generate heatmap
    heatmap, overlay, predictions = gradcam.generate_heatmap(preprocessed)
    
    # Verify shapes
    assert heatmap.shape == (224, 224, 3), "Heatmap should be 224x224x3"
    assert overlay.shape == (224, 224, 3), "Overlay should be 224x224x3"
    assert len(predictions[0]) == len(engine.class_names), "Predictions length matches classes"
    
    # Verify heatmap values
    assert heatmap.min() >= 0 and heatmap.max() <= 255, "Heatmap values in valid range"
    
    print(f"✓ Heatmap shape: {heatmap.shape}")
    print(f"✓ Predicted class: {engine.class_names[np.argmax(predictions[0])]}")


def test_explain_prediction():
    """Test full explanation generation"""
    from services.ml_engine import get_ml_engine
    
    engine = get_ml_engine()
    if not engine.model_loaded:
        engine.load_model()
    
    # Create test image
    image_bytes = create_test_image()
    
    # Generate explanation
    result = engine.explain_prediction(image_bytes)
    
    # Verify response structure
    assert 'explanation' in result
    assert 'heatmap' in result
    assert 'overlay' in result
    assert 'predictions' in result
    
    explanation = result['explanation']
    assert 'predicted_class' in explanation
    assert 'confidence' in explanation
    assert 'focus_areas' in explanation
    assert 'explanation_text' in explanation
    
    print(f"✓ Explanation: {explanation['explanation_text']}")
    print(f"✓ Focus: {explanation['focus_areas']['description']}")


def test_api_endpoint():
    """Test Grad-CAM API endpoint"""
    from fastapi.testclient import TestClient
    from main import app
    
    client = TestClient(app)
    
    # Create test image
    image_bytes = create_test_image()
    
    # Call API
    response = client.post(
        "/api/ml/explain",
        files={"file": ("test.jpg", image_bytes, "image/jpeg")}
    )
    
    assert response.status_code == 200
    
    data = response.json()
    assert 'explanation' in data
    assert 'heatmap_base64' in data
    assert 'overlay_base64' in data
    
    print(f"✓ API response received")
    print(f"✓ Confidence: {data['explanation']['confidence']:.2%}")


if __name__ == "__main__":
    print("Running Grad-CAM tests...")
    test_gradcam_initialization()
    test_heatmap_generation()
    test_explain_prediction()
    test_api_endpoint()
    print("\n✅ All Grad-CAM tests passed!")
```

---

## 5. Performance Considerations

### 5.1 Computational Cost

**Baseline (prediction only):** 64.86ms  
**With Grad-CAM:** ~150-200ms (2-3x slower)

**Breakdown:**
- Forward pass: 65ms
- Gradient computation: 40ms
- Heatmap generation: 25ms
- Overlay creation: 20ms

### 5.2 Optimization Strategies

**1. Cache Grad-CAM model:**
```python
# Initialize once, reuse
_gradcam_cache = {}

def get_gradcam_cached(model_version):
    if model_version not in _gradcam_cache:
        _gradcam_cache[model_version] = GradCAM(model)
    return _gradcam_cache[model_version]
```

**2. Optional feature:**
```python
# Only compute when requested
@router.post("/predict")
async def predict(file: UploadFile, explain: bool = False):
    result = engine.predict(image_bytes)
    
    if explain:
        explanation = engine.explain_prediction(image_bytes)
        result['explanation'] = explanation
    
    return result
```

**3. Async processing:**
```python
# For non-critical path
import asyncio

async def explain_async(image_bytes):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, engine.explain_prediction, image_bytes)
```

---

## 6. User Experience

### 6.1 When to Show Explanations

**Always show:**
- Low confidence predictions (<70%)
- User requested explanation
- Educational mode

**Optionally show:**
- High confidence (>90%) - less useful
- Rapid batch processing - too slow

### 6.2 Explanation Guidelines

**Good Explanation:**
```
"The model detected Nitrogen Deficiency with high confidence (92%). 
The highlighted yellow regions show the characteristic yellowing 
pattern on older leaves, which is the primary symptom the model 
learned to recognize for this deficiency."
```

**What to Avoid:**
```
"The model thinks this is nitrogen deficiency."  # Too vague
"Heatmap shows activation in conv layer 142."  # Too technical
```

---

## 7. Validation

### 7.1 Sanity Checks

**Test Cases:**

1. **Healthy leaf** → Should highlight whole leaf uniformly
2. **Edge/tip deficiency** → Should highlight edges/tips
3. **Interveinal chlorosis** → Should highlight between veins
4. **Background objects** → Should NOT highlight background

### 7.2 Expert Review

**Process:**
1. Generate Grad-CAM for 100 random test images
2. Show to plant pathologist
3. Ask: "Does highlighted region make sense?"
4. Target: >90% agreement

**Red Flags:**
- Highlighting background instead of leaf
- Highlighting entire image uniformly
- Ignoring obvious symptoms
- Inconsistent focus between similar images

---

## 8. Limitations and Disclaimers

### 8.1 Known Limitations

❌ **Not perfect:** Grad-CAM approximates model attention, not exact reasoning  
❌ **Can be misleading:** Sometimes highlights correct regions for wrong reasons  
❌ **Computationally expensive:** 2-3x slower than prediction alone  
❌ **Works best for CNNs:** Effectiveness varies by architecture

### 8.2 User Disclaimer

**Display in UI:**
```
ℹ️ Visual Explanation

This heatmap shows which parts of the image were most important 
for the AI's decision. While generally reliable, it's an 
approximation and should be used as a guide, not absolute truth.

For critical decisions, consult with agricultural experts.
```

---

## 9. Future Enhancements

### 9.1 Grad-CAM++

**Improvement over Grad-CAM:**
- Better localization
- Works better with multiple objects
- More accurate for low-confidence predictions

### 9.2 Guided Grad-CAM

**Combination of:**
- Grad-CAM (class-specific)
- Guided backpropagation (high-resolution)
- Result: Sharper, more detailed visualizations

### 9.3 LIME Integration

**Alternative explanation method:**
- Perturbs input regions
- Measures impact on prediction
- Complements Grad-CAM

---

## 10. Deployment Checklist

**Before deploying Grad-CAM feature:**

- [ ] Install dependencies: `opencv-python`
- [ ] Add Grad-CAM endpoint to API
- [ ] Test with various image types
- [ ] Verify heatmap overlays are correct
- [ ] Add frontend component
- [ ] Performance test (should be <200ms)
- [ ] Expert validation (>90% agreement)
- [ ] Add user disclaimer
- [ ] Document API endpoint
- [ ] Update model card

---

## 11. Success Criteria

**Phase 18.3 Complete When:**

✅ Grad-CAM implementation working  
✅ API endpoint functional (`/api/ml/explain`)  
✅ Frontend displays heatmap overlay  
✅ Performance <200ms average  
✅ Expert validation >90% agreement  
✅ Tests passing  
✅ Documentation complete

**Expected Impact:**

- **User trust:** +20-30% (users see reasoning)
- **Educational value:** High (farmers learn symptoms)  
- **Debugging:** Identify model failures quickly  
- **Adoption:** Increase usage by showing transparency

---

## Dependencies

```bash
# requirements.txt additions
opencv-python>=4.8.0
```

---

## Quick Start

```python
# 1. Initialize GradCAM
from services.gradcam import GradCAM
from services.ml_engine import get_ml_engine

engine = get_ml_engine()
gradcam = GradCAM(engine.model)

# 2. Generate explanation
result = engine.explain_prediction(image_bytes)

# 3. Display
# result['overlay'] = heatmap overlaid on image
# result['explanation'] = text explanation
```

---

**Status:** ✅ Ready for implementation  
**Estimated Time:** 2-3 hours (coding + testing)  
**Priority:** HIGH (high user value, relatively easy)
