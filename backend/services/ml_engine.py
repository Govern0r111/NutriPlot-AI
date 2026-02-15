"""
ML Engine - Machine Learning Model Integration

This module handles all ML-related operations including:
- Model loading and initialization
- Image preprocessing for inference
- Nutrient deficiency prediction
- Confidence scoring and thresholding
"""

import io
import time
import logging
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
import numpy as np
from PIL import Image

# Retry logic for resilient inference
from utils.retry import retry_ml_inference

# TensorFlow imports
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input as mobilenet_preprocess
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    tf = None
    keras = None
    mobilenet_preprocess = None

from config import settings

logger = logging.getLogger(__name__)


# Deficiency class labels (UPDATED - matches trained model v1.0)
# Class mapping: 0=Healthy, 1=Nitrogen Deficiency, 2=Potassium Deficiency
DEFICIENCY_CLASSES = [
    "Healthy",                    # Index 0
    "Nitrogen Deficiency",        # Index 1
    "Potassium Deficiency"        # Index 2
]


class MLEngine:
    """Machine Learning Engine for nutrient deficiency detection"""
    
    # Model configuration
    INPUT_SIZE = (224, 224)  # MobileNetV2 standard input size
    INPUT_SHAPE = (224, 224, 3)
    CONFIDENCE_THRESHOLD = 0.7  # Minimum confidence for valid prediction
    
    def __init__(self):
        """Initialize ML Engine"""
        self.model = None
        self.model_loaded = False
        self.model_version = settings.MODEL_VERSION
        self.model_path = settings.MODEL_PATH
        
    def load_model(self) -> bool:
        """
        Load TensorFlow/Keras model from file
        
        This should be called once during application startup.
        
        Returns:
            True if model loaded successfully, False otherwise
        """
        if not TENSORFLOW_AVAILABLE:
            logger.error("❌ TensorFlow not installed! Install with: pip install tensorflow")
            return False
        
        try:
            logger.info(f"📦 Loading ML model from: {self.model_path}")
            
            # Check if model file exists
            model_file = Path(self.model_path)
            
            if not model_file.exists():
                logger.warning(
                    f"⚠️  Model file not found: {self.model_path}\n"
                    "   Creating placeholder model for development.\n"
                    "   Replace with actual trained model for production!"
                )
                self._create_placeholder_model()
                return True
            
            # Load model
            start_time = time.time()
            self.model = keras.models.load_model(self.model_path)
            load_time = time.time() - start_time
            
            # Verify model input shape
            input_shape = self.model.input_shape
            logger.info(f"✅ Model loaded successfully in {load_time:.2f}s")
            logger.info(f"   - Input shape: {input_shape}")
            logger.info(f"   - Output shape: {self.model.output_shape}")
            logger.info(f"   - Model version: {self.model_version}")
            logger.info(f"   - Classes: {len(DEFICIENCY_CLASSES)}")
            
            # Verify input shape matches expectations
            expected_shape = (None, *self.INPUT_SHAPE)
            if input_shape != expected_shape:
                logger.warning(
                    f"⚠️  Model input shape {input_shape} differs from expected {expected_shape}"
                )
            
            self.model_loaded = True
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to load model: {str(e)}")
            logger.error("   Make sure the model file is a valid Keras/TensorFlow model")
            return False
    
    def _create_placeholder_model(self):
        """
        Create a simple placeholder model for development/testing
        
        This is used when the actual model file is not available.
        Replace with your trained model in production!
        """
        logger.info("🔨 Creating placeholder MobileNetV2-based model...")
        
        # Create simple sequential model with MobileNetV2 base
        base_model = keras.applications.MobileNetV2(
            input_shape=self.INPUT_SHAPE,
            include_top=False,
            weights='imagenet',
            pooling='avg'
        )
        
        # Freeze base model
        base_model.trainable = False
        
        # Add classification head
        model = keras.Sequential([
            base_model,
            keras.layers.Dense(128, activation='relu'),
            keras.layers.Dropout(0.3),
            keras.layers.Dense(len(DEFICIENCY_CLASSES), activation='softmax')
        ])
        
        # Compile model
        model.compile(
            optimizer='adam',
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        self.model_loaded = True
        
        logger.info("✅ Placeholder model created (using MobileNetV2 + random weights)")
        logger.warning("   ⚠️  This is NOT a trained model - predictions will be random!")
        logger.warning("   ⚠️  Train a proper model and save to: {self.model_path}")
    
    def preprocess_image(self, image_data: bytes) -> np.ndarray:
        """
        Preprocess image for model inference
        
        Steps:
        1. Decode image bytes to PIL Image
        2. Convert to RGB if needed
        3. Resize to 224x224
        4. Convert to NumPy array
        5. Apply MobileNetV2 preprocessing
        6. Add batch dimension
        
        Args:
            image_data: Raw image bytes (JPEG, PNG, etc.)
            
        Returns:
            Preprocessed NumPy array ready for model.predict()
            Shape: (1, 224, 224, 3)
            
        Raises:
            ValueError: If image cannot be decoded or processed
        """
        try:
            # Step 1: Decode image bytes to PIL Image
            img = Image.open(io.BytesIO(image_data))
            
            # Step 2: Convert to RGB if needed
            if img.mode != 'RGB':
                if img.mode in ('RGBA', 'LA'):
                    # Create white background
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'RGBA':
                        background.paste(img, mask=img.split()[-1])
                    else:
                        background.paste(img)
                    img = background
                else:
                    img = img.convert('RGB')
            
            # Step 3: Resize to model input size (224x224)
            img = img.resize(self.INPUT_SIZE, Image.Resampling.LANCZOS)
            
            # Step 4: Convert to NumPy array
            img_array = np.array(img, dtype=np.float32)
            
            # Verify shape
            if img_array.shape != self.INPUT_SHAPE:
                raise ValueError(
                    f"Image shape {img_array.shape} does not match "
                    f"expected {self.INPUT_SHAPE}"
                )
            
            # Step 5: Apply MobileNetV2 preprocessing
            # Scales pixel values to [-1, 1] range
            img_array = mobilenet_preprocess(img_array)
            
            # Step 6: Add batch dimension
            # Shape: (224, 224, 3) -> (1, 224, 224, 3)
            img_array = np.expand_dims(img_array, axis=0)
            
            logger.debug(f"✅ Image preprocessed: {img_array.shape}")
            
            return img_array
            
        except Exception as e:
            logger.error(f"❌ Image preprocessing failed: {str(e)}")
            raise ValueError(f"Failed to preprocess image: {str(e)}")
    
    def predict(self, image_data: bytes) -> Dict[str, Any]:
        """
        Predict nutrient deficiency from image
        
        Args:
            image_data: Raw image bytes
            
        Returns:
            Dictionary with:
            - deficiency: Predicted deficiency class name
            - confidence: Confidence score (0-1)
            - all_predictions: Dict of all class probabilities
            - is_conclusive: Whether confidence exceeds threshold
            - processing_time_ms: Inference time in milliseconds
            
        Raises:
            RuntimeError: If model not loaded
            ValueError: If image preprocessing fails
        """
        if not self.model_loaded:
            raise RuntimeError(
                "Model not loaded! Call load_model() first or check model file exists."
            )
        
        try:
            start_time = time.time()
            
            # Preprocess image
            preprocessed = self.preprocess_image(image_data)
            preprocess_time = time.time() - start_time
            
            # Run inference
            inference_start = time.time()
            predictions = self.model.predict(preprocessed, verbose=0)
            inference_time = time.time() - inference_start
            
            # Extract predictions (first batch item)
            pred_probs = predictions[0]
            
            # Get top prediction
            top_class_idx = np.argmax(pred_probs)
            top_confidence = float(pred_probs[top_class_idx])
            top_class = DEFICIENCY_CLASSES[top_class_idx]
            
            # Check if confidence exceeds threshold
            is_conclusive = top_confidence >= self.CONFIDENCE_THRESHOLD
            
            # Create predictions dictionary
            all_predictions = {
                DEFICIENCY_CLASSES[i]: float(pred_probs[i])
                for i in range(len(DEFICIENCY_CLASSES))
            }
            
            # Calculate total processing time
            total_time = time.time() - start_time
            processing_time_ms = int(total_time * 1000)
            
            result = {
                "deficiency": top_class,
                "confidence": round(top_confidence, 4),
                "all_predictions": all_predictions,
                "is_conclusive": is_conclusive,
                "processing_time_ms": processing_time_ms,
                "preprocess_time_ms": int(preprocess_time * 1000),
                "inference_time_ms": int(inference_time * 1000)
            }
            
            # Log prediction
            status = "✅" if is_conclusive else "⚠️"
            logger.info(
                f"{status} Prediction: {top_class} "
                f"(confidence: {top_confidence:.2%}, "
                f"time: {processing_time_ms}ms)"
            )
            
            if not is_conclusive:
                logger.warning(
                    f"   Low confidence prediction (< {self.CONFIDENCE_THRESHOLD:.0%}). "
                    "Consider manual review."
                )
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Prediction failed: {str(e)}")
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded model
        
        Returns:
            Dictionary with model details
        """
        if not self.model_loaded:
            return {
                "loaded": False,
                "error": "Model not loaded"
            }
        
        return {
            "loaded": True,
            "version": self.model_version,
            "path": self.model_path,
            "input_shape": self.INPUT_SHAPE,
            "classes": DEFICIENCY_CLASSES,
            "num_classes": len(DEFICIENCY_CLASSES),
            "confidence_threshold": self.CONFIDENCE_THRESHOLD,
            "tensorflow_version": tf.__version__ if TENSORFLOW_AVAILABLE else "Not installed"
        }


# Global ML engine instance
_ml_engine: Optional[MLEngine] = None


def get_ml_engine() -> MLEngine:
    """
    Get global ML engine instance (singleton pattern)
    
    Returns:
        MLEngine instance
    """
    global _ml_engine
    
    if _ml_engine is None:
        _ml_engine = MLEngine()
    
    return _ml_engine


def load_model() -> bool:
    """
    Load ML model (called during application startup)
    
    Returns:
        True if successful
    """
    engine = get_ml_engine()
    return engine.load_model()


def predict_deficiency(image_data: bytes) -> Dict[str, Any]:
    """
    Predict nutrient deficiency from image (convenience function)
    
    Args:
        image_data: Raw image bytes
        
    Returns:
        Prediction results dictionary
    """
    engine = get_ml_engine()
    return engine.predict(image_data)


def get_model_info() -> Dict[str, Any]:
    """
    Get model information (convenience function)
    
    Returns:
        Model info dictionary
    """
    engine = get_ml_engine()
    return engine.get_model_info()
