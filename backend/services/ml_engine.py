"""
ML Engine - Machine Learning Model Integration

This module handles all ML-related operations including:
- Model loading and initialization
- Image preprocessing for inference
- Nutrient deficiency prediction
- Confidence scoring and thresholding
- Error handling and monitoring (Phase 16)
"""

import io
import time
import logging
import hashlib
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
import numpy as np
from PIL import Image, UnidentifiedImageError

# Retry logic for resilient inference
from utils.retry import retry_ml_inference

# TensorFlow imports
try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras.applications.mobilenet_v2 import (
        preprocess_input as mobilenet_preprocess,
        decode_predictions,
        MobileNetV2,
    )

    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    tf = None
    keras = None
    mobilenet_preprocess = None
    decode_predictions = None
    MobileNetV2 = None

from config import settings

# Phase 16: Enhanced logging
logger = logging.getLogger(__name__)


# Custom ML exceptions for better error handling (Phase 16.1)
class MLError(Exception):
    """Base exception for ML-related errors"""

    pass


class ModelNotLoadedError(MLError):
    """Raised when model is not loaded"""

    pass


class ImageProcessingError(MLError):
    """Raised when image preprocessing fails"""

    pass


class InferenceError(MLError):
    """Raised when model inference fails"""

    pass


class CorruptedImageError(ImageProcessingError):
    """Raised when image file is corrupted or invalid"""

    pass


class InvalidImageDimensionsError(ImageProcessingError):
    """Raised when image dimensions are invalid"""

    pass


class InvalidSubjectError(ImageProcessingError):
    """Raised when image doesn't contain a plant leaf"""

    pass


# Deficiency class labels (UPDATED - matches trained model v1.0)
# Class mapping: 0=Healthy, 1=Nitrogen Deficiency, 2=Potassium Deficiency
DEFICIENCY_CLASSES = [
    "Healthy",  # Index 0
    "Nitrogen Deficiency",  # Index 1
    "Potassium Deficiency",  # Index 2
]

# ---------------------------------------------------------------------------
# Fertilizer recommendation lookup
# Each entry: fertilizer, dose, application_method, timing, urgency, notes
# ---------------------------------------------------------------------------
FERTILIZER_RECOMMENDATIONS: dict = {
    "Healthy": {
        "fertilizer": "None required",
        "dose": "—",
        "application_method": "No immediate action needed",
        "timing": "Continue regular monitoring every 2–4 weeks",
        "urgency": "none",
        "notes": "Plant appears healthy. Maintain current nutrient programme.",
    },
    "Nitrogen Deficiency": {
        "fertilizer": "Urea (46-0-0)  or  Ammonium Nitrate (34-0-0)",
        "dose": "40–60 kg N/ha  (approx. 87–130 kg Urea/ha)",
        "application_method": (
            "Broadcast and lightly incorporate, or apply via fertigation / foliar spray "
            "(2% urea solution) for fast uptake"
        ),
        "timing": (
            "Apply as soon as deficiency is confirmed. "
            "Split into 2 applications 2–3 weeks apart for severe cases."
        ),
        "urgency": "high",
        "notes": (
            "Nitrogen is highly mobile — symptoms appear first on older (lower) leaves as yellowing. "
            "Avoid over-application; excess N promotes vegetative growth at expense of yield."
        ),
    },
    "Potassium Deficiency": {
        "fertilizer": "Muriate of Potash / MOP (0-0-60)  or  Sulphate of Potash / SOP (0-0-50)",
        "dose": "60–90 kg K₂O/ha  (approx. 100–150 kg MOP/ha)",
        "application_method": (
            "Broadcast and incorporate before irrigation, or band-apply near root zone. "
            "Avoid contact with seed."
        ),
        "timing": (
            "Apply at early growth stages for best uptake. "
            "For standing crops, top-dress and irrigate immediately."
        ),
        "urgency": "medium",
        "notes": (
            "Potassium deficiency appears as brown/scorched leaf margins on older leaves. "
            "Use SOP (sulphate form) for chloride-sensitive crops (e.g. tobacco, potato, tomato)."
        ),
    },
    "Phosphorus Deficiency": {
        "fertilizer": "Single Super Phosphate / SSP (0-16-0)  or  DAP (18-46-0)",
        "dose": "40–60 kg P₂O₅/ha  (approx. 250–375 kg SSP/ha  or  87–130 kg DAP/ha)",
        "application_method": (
            "Band apply at sowing/planting for best efficiency. "
            "Broadcast and incorporate in established fields."
        ),
        "timing": (
            "Apply before or at planting for maximum benefit. "
            "Foliar application (0.5% DAP solution) provides temporary relief in standing crops."
        ),
        "urgency": "medium",
        "notes": (
            "Phosphorus deficiency causes purple/reddish discolouration on leaves and stunted roots. "
            "Ensure pH is optimally balanced."
        ),
    },
}

# Fallback for any class not in the table
_DEFAULT_RECOMMENDATION = {
    "fertilizer": "Consult agronomist",
    "dose": "—",
    "application_method": "Seek professional advice based on leaf diagnosis",
    "timing": "As soon as possible",
    "urgency": "medium",
    "notes": "Deficiency type not yet in recommendation database. Please consult a local agronomist.",
}


from services.ai_recommendations import generate_ai_recommendation


def get_recommendation(deficiency: str) -> dict:
    """
    Return actionable fertilizer recommendation for a detected deficiency.
    Integrates AI-powered recommendations (like Hugging Face) if available,
    falling back to static dictionary lookup.

    Args:
        deficiency: Deficiency class name (e.g. 'Nitrogen Deficiency')

    Returns:
        Dict with fertilizer, dose, application_method, timing, urgency, notes
    """
    static_rec = FERTILIZER_RECOMMENDATIONS.get(deficiency, _DEFAULT_RECOMMENDATION)

    if deficiency == "Healthy":
        return static_rec

    return generate_ai_recommendation(deficiency, static_rec)


class MLEngine:
    """Machine Learning Engine for nutrient deficiency detection"""

    # Model configuration
    INPUT_SIZE = (224, 224)  # MobileNetV2 standard input size
    INPUT_SHAPE = (224, 224, 3)
    CONFIDENCE_THRESHOLD = 0.7  # Minimum confidence for valid prediction

    # Phase 16.3: Model deployment tracking
    EXPECTED_MODEL_CHECKSUM = None  # Set this after training (MD5 hash)
    MIN_INFERENCE_TIME_MS = 10  # Minimum expected inference time
    MAX_INFERENCE_TIME_MS = 5000  # Maximum acceptable inference time

    def __init__(self):
        """Initialize ML Engine"""
        self.model = None
        self.gatekeeper_model = None
        self.model_loaded = False
        self.model_version = settings.MODEL_VERSION
        self.model_path = settings.MODEL_PATH
        self.model_checksum = None  # Phase 16.3
        self.prediction_count = 0  # Phase 16.2: Track prediction count
        self.total_inference_time = 0.0  # Phase 16.2: Track total inference time

    def _calculate_file_checksum(self, file_path: Path) -> str:
        """
        Calculate MD5 checksum of model file (Phase 16.3)

        Args:
            file_path: Path to model file

        Returns:
            MD5 checksum hex string
        """
        md5_hash = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                # Read in chunks to handle large files
                for chunk in iter(lambda: f.read(4096), b""):
                    md5_hash.update(chunk)
            return md5_hash.hexdigest()
        except Exception as e:
            logger.warning(f"⚠️  Could not calculate checksum: {e}")
            return None

    def load_model(self) -> bool:
        """
        Load TensorFlow/Keras model from file (Phase 16: Enhanced validation)

        This should be called once during application startup.

        Returns:
            True if model loaded successfully, False otherwise
        """
        if not TENSORFLOW_AVAILABLE:
            logger.error(
                "❌ TensorFlow not installed! Install with: pip install tensorflow"
            )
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

            # Phase 16.3: Calculate and verify model checksum
            logger.info("🔐 Verifying model file integrity...")
            self.model_checksum = self._calculate_file_checksum(model_file)
            if self.model_checksum:
                logger.info(f"   Model checksum: {self.model_checksum}")

                # Verify against expected checksum if set
                if self.EXPECTED_MODEL_CHECKSUM:
                    if self.model_checksum != self.EXPECTED_MODEL_CHECKSUM:
                        logger.error(
                            f"❌ Model checksum mismatch!\n"
                            f"   Expected: {self.EXPECTED_MODEL_CHECKSUM}\n"
                            f"   Got:      {self.model_checksum}\n"
                            f"   Model file may be corrupted or incorrect version!"
                        )
                        return False
                    logger.info("✅ Model checksum verified")

            # Load model
            start_time = time.time()
            try:
                self.model = keras.models.load_model(self.model_path)
            except Exception as e:
                logger.error(f"❌ Failed to load model file: {str(e)}")
                logger.error(
                    "   The model file may be corrupted or incompatible with current TensorFlow version."
                )
                return False

            load_time = time.time() - start_time

            # Verify model input shape
            input_shape = self.model.input_shape
            logger.info(f"✅ Model loaded successfully in {load_time:.2f}s")
            logger.info(f"   - Input shape: {input_shape}")
            logger.info(f"   - Output shape: {self.model.output_shape}")
            logger.info(f"   - Model version: {self.model_version}")
            logger.info(f"   - Classes: {len(DEFICIENCY_CLASSES)}")
            logger.info(f"   - TensorFlow version: {tf.__version__}")

            # Verify input shape matches expectations
            expected_shape = (None, *self.INPUT_SHAPE)
            if input_shape != expected_shape:
                logger.warning(
                    f"⚠️  Model input shape {input_shape} differs from expected {expected_shape}"
                )

            # Phase 16.3: Perform warmup prediction to verify model works
            logger.info("🔥 Warming up model with test prediction...")
            try:
                dummy_image = np.random.rand(1, *self.INPUT_SHAPE).astype(np.float32)
                warmup_start = time.time()
                _ = self.model.predict(dummy_image, verbose=0)
                warmup_time_ms = int((time.time() - warmup_start) * 1000)
                logger.info(f"✅ Warmup prediction successful ({warmup_time_ms}ms)")

                # Verify warmup time is reasonable
                if warmup_time_ms > self.MAX_INFERENCE_TIME_MS:
                    logger.warning(
                        f"⚠️  Warmup inference time ({warmup_time_ms}ms) exceeds maximum "
                        f"threshold ({self.MAX_INFERENCE_TIME_MS}ms). Performance may be degraded."
                    )
            except Exception as e:
                logger.error(f"❌ Warmup prediction failed: {str(e)}")
                logger.error("   Model may not be functional!")
                return False

            # Initialize Gatekeeper model (MobileNetV2 ImageNet)
            logger.info(
                "🛡️ Loading general ImageNet model for Gatekeeper (OOD detection)..."
            )
            try:
                gatekeeper_start = time.time()
                self.gatekeeper_model = MobileNetV2(weights="imagenet")
                # Warmup gatekeeper
                dummy_gatekeeper_image = mobilenet_preprocess(dummy_image * 255.0)
                _ = self.gatekeeper_model.predict(dummy_gatekeeper_image, verbose=0)
                gatekeeper_time = time.time() - gatekeeper_start
                logger.info(
                    f"✅ Gatekeeper loaded and warmed up in {gatekeeper_time:.2f}s"
                )
            except Exception as e:
                logger.error(f"❌ Failed to load Gatekeeper model: {str(e)}")
                # We can still proceed if gatekeeper fails, but log heavily
                logger.error("   OOD detection will be disabled.")

            self.model_loaded = True
            logger.info("🎉 ML Engine ready for predictions!")
            return True

        except Exception as e:
            logger.error(f"❌ Unexpected error loading model: {str(e)}", exc_info=True)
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
            weights="imagenet",
            pooling="avg",
        )

        # Freeze base model
        base_model.trainable = False

        # Add classification head
        model = keras.Sequential(
            [
                base_model,
                keras.layers.Dense(128, activation="relu"),
                keras.layers.Dropout(0.3),
                keras.layers.Dense(len(DEFICIENCY_CLASSES), activation="softmax"),
            ]
        )

        # Compile model
        model.compile(
            optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"]
        )

        self.model = model
        self.model_loaded = True

        logger.info("✅ Placeholder model created (using MobileNetV2 + random weights)")
        logger.warning(
            "   ⚠️  This is NOT a trained model - predictions will be random!"
        )
        logger.warning("   ⚠️  Train a proper model and save to: {self.model_path}")

    def preprocess_image(self, image_data: bytes) -> np.ndarray:
        """
        Preprocess image for model inference (Phase 16: Enhanced error handling)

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
            CorruptedImageError: If image cannot be decoded
            InvalidImageDimensionsError: If image dimensions are invalid
            ImageProcessingError: For other preprocessing errors
        """
        try:
            # Phase 16.1: Validate input
            if not image_data or len(image_data) == 0:
                raise CorruptedImageError("Empty image data provided")

            # Log preprocessing start (Phase 16.2)
            logger.debug(f"🖼️  Preprocessing image ({len(image_data)} bytes)")

            # Step 1: Decode image bytes to PIL Image
            try:
                img = Image.open(io.BytesIO(image_data))
            except UnidentifiedImageError:
                raise CorruptedImageError(
                    "Cannot identify image file. File may be corrupted or not a valid image format."
                )
            except Exception as e:
                raise CorruptedImageError(f"Failed to decode image: {str(e)}")

            # Phase 16.1: Validate image dimensions
            width, height = img.size
            min_size = 50  # Minimum acceptable dimension
            max_size = 10000  # Maximum acceptable dimension

            if width < min_size or height < min_size:
                raise InvalidImageDimensionsError(
                    f"Image too small: {width}x{height}. Minimum size: {min_size}x{min_size}"
                )

            if width > max_size or height > max_size:
                raise InvalidImageDimensionsError(
                    f"Image too large: {width}x{height}. Maximum size: {max_size}x{max_size}"
                )

            logger.debug(f"   Original size: {width}x{height}, mode: {img.mode}")

            # Step 2: Convert to RGB if needed
            if img.mode != "RGB":
                if img.mode in ("RGBA", "LA"):
                    # Create white background
                    background = Image.new("RGB", img.size, (255, 255, 255))
                    if img.mode == "RGBA":
                        background.paste(img, mask=img.split()[-1])
                    else:
                        background.paste(img)
                    img = background
                else:
                    img = img.convert("RGB")
                logger.debug(f"   Converted to RGB from {img.mode}")

            # Step 3: Resize to model input size (224x224)
            img = img.resize(self.INPUT_SIZE, Image.Resampling.LANCZOS)

            # Step 4: Convert to NumPy array
            try:
                img_array = np.array(img, dtype=np.float32)
            except MemoryError:
                raise ImageProcessingError(
                    "Out of memory while converting image to array. Image may be too large."
                )

            # Verify shape
            if img_array.shape != self.INPUT_SHAPE:
                raise ImageProcessingError(
                    f"Image shape {img_array.shape} does not match "
                    f"expected {self.INPUT_SHAPE}"
                )

            # Step 5: Add batch dimension
            # Shape: (224, 224, 3) -> (1, 224, 224, 3)
            img_array = np.expand_dims(img_array, axis=0)

            logger.debug(f"✅ Image preprocessed: {img_array.shape}")

            return img_array

        except (CorruptedImageError, InvalidImageDimensionsError, ImageProcessingError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            # Catch any unexpected errors
            logger.error(
                f"❌ Unexpected error in image preprocessing: {str(e)}", exc_info=True
            )
            raise ImageProcessingError(f"Unexpected preprocessing error: {str(e)}")

    def is_leaf(self, preprocessed_image_array: np.ndarray) -> Tuple[bool, list]:
        """
        Runs the generic MobileNetV2 Gatekeeper to check if the image is out-of-distribution (e.g., human, ball).
        Returns (is_valid: bool, top_predictions: list).
        """
        if not self.gatekeeper_model:
            # If gatekeeper failed to load, fail open (allow it)
            return True, []

        try:
            logger.debug("🛡️ Running Gatekeeper OOD check...")
            # Gatekeeper expects [-1, 1] range (MobileNetV2 standard)
            gatekeeper_input = mobilenet_preprocess(preprocessed_image_array.copy())
            preds = self.gatekeeper_model.predict(gatekeeper_input, verbose=0)
            decoded = decode_predictions(preds, top=5)[0]

            # Words indicating things that are generally acceptable as "plants" or "leaves" or "crops"
            # It's an inverted list. If we don't see any of these, we reject it.
            plant_keywords = [
                "leaf",
                "plant",
                "pot",
                "flower",
                "tree",
                "fruit",
                "vegetable",
                "crop",
                "grass",
                "daisy",
                "broccoli",
                "corn",
                "cucumber",
                "mushroom",
                "acorn",
                "hip",
                "bell_pepper",
                "cardoon",
                "Granny_Smith",
                "strawberry",
                "orange",
                "lemon",
                "fig",
                "pineapple",
                "banana",
                "jackfruit",
                "pomegranate",
                "apple",
                "greenhouse",
                "earthstar",
                "cabbage",
            ]

            # Check if any top 5 predictions relate to our plant keywords
            is_valid = False
            for _, class_name, confidence in decoded:
                for kw in plant_keywords:
                    if kw in class_name.lower():
                        is_valid = True
                        break
                if is_valid:
                    break

            if not is_valid:
                pred_names = [f"{name} ({conf:.1%})" for _, name, conf in decoded]
                logger.warning(
                    f"🛡️ Gatekeeper REJECTED image. Top predictions: {', '.join(pred_names)}"
                )

            return is_valid, decoded

        except Exception as e:
            logger.error(
                f"❌ Gatekeeper encountered an error: {str(e)}. Permitting image to pass."
            )
            return True, []

    def predict(self, image_data: bytes) -> Dict[str, Any]:
        """
        Predict nutrient deficiency from image (Phase 16: Enhanced monitoring)

        Args:
            image_data: Raw image bytes

        Returns:
            Dictionary with:
            - deficiency: Predicted deficiency class name
            - confidence: Confidence score (0-1)
            - all_predictions: Dict of all class probabilities
            - is_conclusive: Whether confidence exceeds threshold
            - processing_time_ms: Inference time in milliseconds
            - model_version: Model version used

        Raises:
            ModelNotLoadedError: If model not loaded
            ImageProcessingError: If image preprocessing fails
            InferenceError: If model inference fails
        """
        if not self.model_loaded:
            raise ModelNotLoadedError(
                "Model not loaded! Call load_model() first or check model file exists."
            )

            # Phase 16.2: Log prediction request
        prediction_id = hashlib.md5(image_data[:1000]).hexdigest()[:8]
        logger.info(f"🔍 Starting prediction [ID: {prediction_id}]")

        try:
            start_time = time.time()

            # Preprocess image
            try:
                preprocessed = self.preprocess_image(image_data)
                preprocess_time = time.time() - start_time
                logger.debug(f"   Preprocessing: {int(preprocess_time * 1000)}ms")
            except (
                CorruptedImageError,
                InvalidImageDimensionsError,
                ImageProcessingError,
            ) as e:
                logger.error(
                    f"❌ Image preprocessing failed [ID: {prediction_id}]: {str(e)}"
                )
                raise

            # Gatekeeper Check (Is it a plant?)
            is_valid_plant, top_preds = self.is_leaf(preprocessed)
            if not is_valid_plant:
                pred_names = ", ".join([f"{name}" for _, name, conf in top_preds])
                error_msg = f"Subject looks more like a {pred_names} than a leaf."
                logger.error(
                    f"❌ Gatekeeper flagged invalid subject [ID: {prediction_id}]: {error_msg}"
                )
                raise InvalidSubjectError(error_msg)

            # Run inference
            inference_start = time.time()
            try:
                # Custom model was trained with rescale=1./255 ([0, 1] range)
                model_input = preprocessed / 255.0
                predictions = self.model.predict(model_input, verbose=0)
            except MemoryError:
                error_msg = "Out of memory during inference. Try reducing image size or freeing memory."
                logger.error(f"❌ {error_msg} [ID: {prediction_id}]")
                raise InferenceError(error_msg)
            except Exception as e:
                error_msg = f"Model inference failed: {str(e)}"
                logger.error(f"❌ {error_msg} [ID: {prediction_id}]", exc_info=True)
                raise InferenceError(error_msg)

            inference_time = time.time() - inference_start
            logger.debug(f"   Inference: {int(inference_time * 1000)}ms")

            # Phase 16.2: Track statistics
            self.prediction_count += 1
            self.total_inference_time += inference_time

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
                "inference_time_ms": int(inference_time * 1000),
                "model_version": self.model_version,  # Phase 16.2
                "prediction_id": prediction_id,  # Phase 16.2
                "recommendation": get_recommendation(top_class),
            }

            # Phase 16.2: Comprehensive logging
            status = "✅" if is_conclusive else "⚠️"
            logger.info(
                f"{status} Prediction complete [ID: {prediction_id}] | "
                f"Class: {top_class} | Confidence: {top_confidence:.2%} | "
                f"Time: {processing_time_ms}ms | Model: {self.model_version}"
            )

            if not is_conclusive:
                logger.warning(
                    f"   Low confidence prediction (< {self.CONFIDENCE_THRESHOLD:.0%}). "
                    "Consider manual review."
                )

            # Phase 16.2: Log all class probabilities for monitoring
            logger.debug(f"   All predictions: {all_predictions}")

            return result

        except (ModelNotLoadedError, ImageProcessingError, InferenceError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            # Catch any unexpected errors
            logger.error(
                f"❌ Unexpected error in prediction [ID: {prediction_id}]: {str(e)}",
                exc_info=True,
            )
            raise InferenceError(f"Unexpected prediction error: {str(e)}")

    def get_model_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded model (Phase 16: Enhanced stats)

        Returns:
            Dictionary with model details and statistics
        """
        if not self.model_loaded:
            return {"loaded": False, "error": "Model not loaded"}

        # Phase 16.2: Calculate average inference time
        avg_inference_time = 0
        if self.prediction_count > 0:
            avg_inference_time = int(
                (self.total_inference_time / self.prediction_count) * 1000
            )

        return {
            "loaded": True,
            "version": self.model_version,
            "path": self.model_path,
            "checksum": self.model_checksum,  # Phase 16.3
            "input_shape": self.INPUT_SHAPE,
            "classes": DEFICIENCY_CLASSES,
            "num_classes": len(DEFICIENCY_CLASSES),
            "confidence_threshold": self.CONFIDENCE_THRESHOLD,
            "tensorflow_version": (
                tf.__version__ if TENSORFLOW_AVAILABLE else "Not installed"
            ),
            # Phase 16.2: Monitoring statistics
            "statistics": {
                "total_predictions": self.prediction_count,
                "avg_inference_time_ms": avg_inference_time,
                "total_inference_time_seconds": round(self.total_inference_time, 2),
            },
        }

    def get_health_status(self) -> Dict[str, Any]:
        """
        Get ML engine health status (Phase 16.2)

        Returns:
            Dictionary with health status information
        """
        status = {
            "healthy": True,
            "model_loaded": self.model_loaded,
            "tensorflow_available": TENSORFLOW_AVAILABLE,
            "issues": [],
        }

        # Check for issues
        if not TENSORFLOW_AVAILABLE:
            status["healthy"] = False
            status["issues"].append("TensorFlow not installed")

        if not self.model_loaded:
            status["healthy"] = False
            status["issues"].append("Model not loaded")

        # Check if model file exists
        if not Path(self.model_path).exists():
            status["healthy"] = False
            status["issues"].append(f"Model file not found: {self.model_path}")

        # Phase 16.3: Check checksum if expected
        if self.EXPECTED_MODEL_CHECKSUM and self.model_checksum:
            if self.model_checksum != self.EXPECTED_MODEL_CHECKSUM:
                status["healthy"] = False
                status["issues"].append(
                    "Model checksum mismatch - file may be corrupted"
                )

        return status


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


def get_ml_health() -> Dict[str, Any]:
    """
    Get ML engine health status (Phase 16.2)

    Returns:
        Health status dictionary
    """
    engine = get_ml_engine()
    return engine.get_health_status()
