"""
Standalone Inference Script for NutriPlot AI Model

This script provides a command-line interface for running inference on crop leaf images
using the trained NutriPlot AI nutrient deficiency detection model. It supports single-image
prediction with confidence scoring and detailed probability outputs.

The model classifies images into three categories:
    - Healthy: Normal, disease-free leaves
    - Nitrogen Deficiency: Chlorosis and yellowing patterns  
    - Potassium Deficiency: Necrosis and brown edges

Usage:
    Basic inference:
        python scripts/inference.py --image path/to/leaf_image.jpg --model models/nutriplot_model_v1.h5
    
    Save results to JSON:
        python scripts/inference.py --image leaf.jpg --model models/nutriplot_model_v1.h5 --output results.json
    
    Using default production model:
        python scripts/inference.py --image leaf.jpg --model models/nutriplot_model_v1.h5

Requirements:
    pip install tensorflow pillow numpy

Model Specifications:
    - Input: RGB images (any size, auto-resized to 224x224)
    - Output: 3-class probabilities with confidence threshold (0.7)
    - Architecture: MobileNetV2 transfer learning
    - Expected Inference Time: ~1000-1500ms on CPU, ~50-100ms on GPU

Author: Person 3 (AI/ML Engineer)
Version: 1.0
Last Updated: February 15, 2026
"""

import argparse
import json
import time
from pathlib import Path
import numpy as np
from PIL import Image

try:
    import tensorflow as tf
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
except ImportError:
    print("Error: TensorFlow not installed. Run: pip install tensorflow")
    exit(1)


# Class labels (must match training order)
CLASS_LABELS = {
    0: "Healthy",
    1: "Nitrogen Deficiency",
    2: "Potassium Deficiency"
}

# Confidence threshold
CONFIDENCE_THRESHOLD = 0.7


def load_model(model_path: str):
    """
    Load a trained Keras model from disk.
    
    Loads a TensorFlow/Keras model file (.h5 format) and displays model architecture
    information including input and output shapes.
    
    Args:
        model_path (str): Path to the trained Keras model file (.h5 format).
            Example: "models/nutriplot_model_v1.h5"
    
    Returns:
        tensorflow.keras.Model: Loaded Keras model ready for inference.
    
    Raises:
        OSError: If the model file is not found or cannot be loaded.
        ValueError: If the model file is corrupted or has invalid format.
    
    Example:
        >>> model = load_model("models/nutriplot_model_v1.h5")
        Loading model from: models/nutriplot_model_v1.h5
        Model loaded successfully!
        Input shape: (None, 224, 224, 3)
        Output shape: (None, 3)
    """
    print(f"Loading model from: {model_path}")
    model = tf.keras.models.load_model(model_path)
    print(f"Model loaded successfully!")
    print(f"Input shape: {model.input_shape}")
    print(f"Output shape: {model.output_shape}")
    return model


def preprocess_image(image_path: str, target_size=(224, 224)):
    """
    Preprocess an image for model input following MobileNetV2 requirements.
    
    Performs the following preprocessing steps:
        1. Load image from disk
        2. Convert to RGB color space (if needed)
        3. Resize to target dimensions (224x224)
        4. Convert to numpy array
        5. Add batch dimension
        6. Apply MobileNetV2-specific preprocessing (normalization to [-1, 1])
    
    Args:
        image_path (str): Path to the input image file. Supports common formats
            (JPEG, PNG, BMP, etc.) as supported by PIL/Pillow.
        target_size (tuple, optional): Target dimensions as (width, height).
            Defaults to (224, 224) as required by MobileNetV2.
    
    Returns:
        numpy.ndarray: Preprocessed image tensor with shape (1, 224, 224, 3)
            ready for model.predict(). Values are normalized to [-1, 1] range.
    
    Raises:
        FileNotFoundError: If the image file does not exist.
        PIL.UnidentifiedImageError: If the file is not a valid image.
        ValueError: If the image cannot be converted to RGB.
    
    Example:
        >>> img_tensor = preprocess_image("leaf.jpg")
        >>> img_tensor.shape
        (1, 224, 224, 3)
        >>> img_tensor.dtype
        dtype('float32')
    
    Note:
        The MobileNetV2 preprocessing scales pixel values from [0, 255] to [-1, 1].
        This is different from standard normalization to [0, 1].
    """
    # Load image
    img = Image.open(image_path)
    
    # Convert to RGB if needed
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Resize
    img = img.resize(target_size, Image.LANCZOS)
    
    # Convert to array
    img_array = np.array(img)
    
    # Expand dimensions for batch
    img_array = np.expand_dims(img_array, axis=0)
    
    # Apply MobileNetV2 preprocessing
    img_array = preprocess_input(img_array)
    
    return img_array


def predict(model, image_tensor):
    """
    Run inference on a preprocessed image and return detailed prediction results.
    
    Performs model prediction and computes:
        - Predicted class label
        - Confidence score for predicted class
        - Confidence threshold check (0.7 = 70%)
        - Inference latency
        - Probability distribution across all classes
    
    Args:
        model (tensorflow.keras.Model): Loaded Keras model.
        image_tensor (numpy.ndarray): Preprocessed image tensor with shape
            (1, 224, 224, 3) from preprocess_image().
    
    Returns:
        dict: Prediction results containing:
            - predicted_class (str): Class label ("Healthy", "Nitrogen Deficiency",
              or "Potassium Deficiency")
            - confidence (float): Confidence score [0.0-1.0] for predicted class
            - is_confident (bool): True if confidence >= 0.7 threshold
            - inference_time_ms (float): Inference latency in milliseconds
            - all_probabilities (dict): Probability for each class {class: probability}
    
    Example:
        >>> result = predict(model, image_tensor)
        >>> print(result)
        {
            'predicted_class': 'Nitrogen Deficiency',
            'confidence': 0.985,
            'is_confident': True,
            'inference_time_ms': 1146.23,
            'all_probabilities': {
                'Healthy': 0.005,
                'Nitrogen Deficiency': 0.985,
                'Potassium Deficiency': 0.010
            }
        }
    
    Note:
        - Predictions with confidence < 0.7 should be flagged for manual review
        - Inference time varies by hardware (CPU: ~1000-1500ms, GPU: ~50-100ms)
        - The model uses softmax activation, so probabilities sum to 1.0
    """
    # Run inference
    start_time = time.time()
    predictions = model.predict(image_tensor, verbose=0)
    inference_time = time.time() - start_time
    
    # Get probabilities
    probabilities = predictions[0]
    
    # Get predicted class
    predicted_class_idx = np.argmax(probabilities)
    predicted_class = CLASS_LABELS[predicted_class_idx]
    confidence = float(probabilities[predicted_class_idx])
    
    # Check confidence threshold
    is_confident = confidence >= CONFIDENCE_THRESHOLD
    
    # Prepare result
    result = {
        "predicted_class": predicted_class,
        "confidence": confidence,
        "is_confident": is_confident,
        "inference_time_ms": round(inference_time * 1000, 2),
        "all_probabilities": {
            CLASS_LABELS[i]: float(probabilities[i])
            for i in range(len(probabilities))
        }
    }
    
    return result


def main():
    """
    Main entry point for the inference script.
    
    Parses command-line arguments, validates inputs, loads the model,
    preprocesses the image, runs prediction, and displays/saves results.
    
    Command-line Arguments:
        --image (required): Path to input image file
        --model (required): Path to trained model file (.h5)
        --output (optional): Path to save results as JSON
    
    Exit Codes:
        0: Success
        1: Error (file not found, invalid format, etc.)
    
    Example:
        $ python scripts/inference.py --image leaf.jpg --model models/nutriplot_model_v1.h5
        Loading model from: models/nutriplot_model_v1.h5
        Model loaded successfully!
        Processing image: leaf.jpg
        Running inference...
        ==================================================
        PREDICTION RESULTS
        ==================================================
        Predicted Class: Nitrogen Deficiency
        Confidence: 98.50%
        Confident: ✓ Yes
        Inference Time: 1146.23 ms
        ==================================================
    """
    parser = argparse.ArgumentParser(description="Run inference on a single image")
    parser.add_argument("--image", required=True, help="Path to input image")
    parser.add_argument("--model", required=True, help="Path to trained model (.h5)")
    parser.add_argument("--output", help="Path to save results JSON", default=None)
    
    args = parser.parse_args()
    
    # Validate inputs
    if not Path(args.image).exists():
        print(f"Error: Image not found: {args.image}")
        exit(1)
    
    if not Path(args.model).exists():
        print(f"Error: Model not found: {args.model}")
        exit(1)
    
    # Load model
    model = load_model(args.model)
    
    # Preprocess image
    print(f"\nProcessing image: {args.image}")
    image_tensor = preprocess_image(args.image)
    
    # Run prediction
    print("Running inference...")
    result = predict(model, image_tensor)
    
    # Display results
    print("\n" + "="*50)
    print("PREDICTION RESULTS")
    print("="*50)
    print(f"Predicted Class: {result['predicted_class']}")
    print(f"Confidence: {result['confidence']:.2%}")
    print(f"Confident: {'✓ Yes' if result['is_confident'] else '✗ No (below threshold)'}")
    print(f"Inference Time: {result['inference_time_ms']} ms")
    print("\nAll Class Probabilities:")
    for class_name, prob in result['all_probabilities'].items():
        print(f"  {class_name}: {prob:.2%}")
    print("="*50)
    
    # Save results if requested
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\nResults saved to: {args.output}")


if __name__ == "__main__":
    main()
