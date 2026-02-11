"""
Standalone Inference Script for NutriPlot AI Model

This script loads a trained model and performs inference on a single image.
Use this to test your model locally before backend integration.

Usage:
    python scripts/inference.py --image path/to/leaf_image.jpg --model models/nutriplot_model_v1.h5

Requirements:
    pip install tensorflow pillow numpy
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
    """Load trained Keras model"""
    print(f"Loading model from: {model_path}")
    model = tf.keras.models.load_model(model_path)
    print(f"Model loaded successfully!")
    print(f"Input shape: {model.input_shape}")
    print(f"Output shape: {model.output_shape}")
    return model


def preprocess_image(image_path: str, target_size=(224, 224)):
    """
    Preprocess image for model input
    
    Args:
        image_path: Path to image file
        target_size: Target dimensions (width, height)
    
    Returns:
        Preprocessed image tensor ready for prediction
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
    Run inference on preprocessed image
    
    Args:
        model: Loaded Keras model
        image_tensor: Preprocessed image
    
    Returns:
        dict with prediction results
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
