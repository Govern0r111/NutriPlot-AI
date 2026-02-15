"""
Model Evaluation Script for NutriPlot AI

This script provides comprehensive evaluation of trained models on test datasets.
It generates detailed performance metrics, confusion matrices, and classification
reports to assess model quality and identify areas for improvement.

Features:
    - Test set evaluation (accuracy, loss)
    - Confusion matrix visualization
    - Per-class precision, recall, F1-score
    - Results saved to JSON and PNG formats
    - Support for custom test datasets

Usage:
    Basic evaluation:
        python scripts/evaluate.py --model models/nutriplot_model_v1.h5 --data data/processed/test
    
    Custom output directory:
        python scripts/evaluate.py --model models/nutriplot_model_v1.h5 --data data/test --output custom_results/

Outputs:
    - evaluation_metrics.json: Complete metrics in JSON format
    - confusion_matrix.png: Heatmap visualization
    - Console output: Classification report

Requirements:
    pip install tensorflow numpy matplotlib seaborn scikit-learn

Expected Test Data Structure:
    data/processed/test/
        ├── Healthy/
        │   ├── image1.jpg
        │   └── image2.jpg
        ├── Nitrogen_Deficiency/
        │   └── ...
        └── Potassium_Deficiency/
            └── ...

Author: Person 3 (AI/ML Engineer)
Version: 1.0
Last Updated: February 15, 2026
"""

import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator


CLASS_LABELS = ["Healthy", "Nitrogen Deficiency", "Potassium Deficiency"]


def load_test_data(data_path: str, batch_size: int = 32):
    """
    Load test dataset from directory structure using Keras ImageDataGenerator.
    
    Expects data organized in subdirectories by class name. Images are automatically
    resized to 224x224 and normalized to [0, 1] range. Shuffle is disabled to maintain
    label correspondence for evaluation metrics.
    
    Args:
        data_path (str): Path to test data directory containing class subdirectories.
            Must follow structure: data_path/class_name/images.jpg
        batch_size (int, optional): Number of images per batch. Defaults to 32.
            Larger batches are faster but require more memory.
    
    Returns:
        tensorflow.keras.preprocessing.image.DirectoryIterator: Test data generator
            yielding batches of (images, labels). Images shape: (batch_size, 224, 224, 3),
            Labels shape: (batch_size, 3) for one-hot encoded classes.
    
    Raises:
        FileNotFoundError: If data_path does not exist.
        ValueError: If no images found in subdirectories.
    
    Example:
        >>> test_gen = load_test_data("data/processed/test")
        Found 1702 images belonging to 3 classes.
        >>> test_gen.class_indices
        {'Healthy': 0, 'Nitrogen_Deficiency': 1, 'Potassium_Deficiency': 2}
    
    Note:
        - shuffle=False ensures predictions align with true labels
        - Rescaling to [0, 1] matches training preprocessing
        - class_mode='categorical' for one-hot encoded labels
    """
    test_datagen = ImageDataGenerator(rescale=1./255)
    
    test_generator = test_datagen.flow_from_directory(
        data_path,
        target_size=(224, 224),
        batch_size=batch_size,
        class_mode='categorical',
        shuffle=False  # Important for evaluation
    )
    
    return test_generator


def evaluate_model(model, test_generator, output_dir: Path):
    """
    Evaluate model on test dataset and generate comprehensive performance metrics.
    
    Performs complete model evaluation including:
        - Overall accuracy and loss on test set
        - Confusion matrix (visualized as heatmap)
        - Per-class precision, recall, and F1-score
        - Classification report (saved to JSON)
    
    Args:
        model (tensorflow.keras.Model): Trained Keras model to evaluate.
        test_generator (DirectoryIterator): Test data generator from load_test_data().
            Must have shuffle=False to ensure label alignment.
        output_dir (Path): Directory to save evaluation outputs (metrics JSON,
            confusion matrix plot). Created if it doesn't exist.
    
    Returns:
        dict: Evaluation metrics containing:
            - test_loss (float): Categorical cross-entropy loss on test set
            - test_accuracy (float): Overall accuracy [0.0-1.0]
            - classification_report (dict): Per-class metrics (precision, recall, F1)
            - confusion_matrix (list): 2D array of predicted vs true labels
    
    Side Effects:
        - Prints evaluation progress and results to console
        - Saves confusion_matrix.png to output_dir
        - Saves evaluation_metrics.json to output_dir
    
    Example:
        >>> metrics = evaluate_model(model, test_gen, Path("results/metrics"))
        Evaluating model on test set...
        1702/1702 [█████] - 45s 26ms/step
        Test Loss: 0.0326
        Test Accuracy: 0.9900 (99.00%)
        ...
        
        >>> metrics['test_accuracy']
        0.9900117516517639
    
    Note:
        - Confusion matrix rows = true labels, columns = predictions
        - Classification report includes precision, recall, F1, and support
        - Results are saved in both visual (PNG) and machine-readable (JSON) formats
    """
    print("Evaluating model on test set...")
    
    # Evaluate
    test_loss, test_accuracy = model.evaluate(test_generator, verbose=1)
    
    print(f"\nTest Loss: {test_loss:.4f}")
    print(f"Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    
    # Generate predictions
    print("\nGenerating predictions...")
    predictions = model.predict(test_generator, verbose=1)
    predicted_classes = np.argmax(predictions, axis=1)
    
    # True labels
    true_classes = test_generator.classes
    
    # Confusion Matrix
    cm = confusion_matrix(true_classes, predicted_classes)
    
    # Plot confusion matrix
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=CLASS_LABELS,
                yticklabels=CLASS_LABELS)
    plt.title('Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    cm_path = output_dir / 'confusion_matrix.png'
    plt.savefig(cm_path)
    print(f"Confusion matrix saved to: {cm_path}")
    plt.close()
    
    # Classification Report
    report = classification_report(
        true_classes, 
        predicted_classes, 
        target_names=CLASS_LABELS,
        output_dict=True
    )
    
    print("\n" + "="*60)
    print("CLASSIFICATION REPORT")
    print("="*60)
    print(classification_report(
        true_classes, 
        predicted_classes, 
        target_names=CLASS_LABELS
    ))
    
    # Save metrics
    metrics = {
        "test_loss": float(test_loss),
        "test_accuracy": float(test_accuracy),
        "classification_report": report,
        "confusion_matrix": cm.tolist()
    }
    
    metrics_path = output_dir / 'evaluation_metrics.json'
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    print(f"\nMetrics saved to: {metrics_path}")
    
    return metrics


def main():
    """
    Main entry point for the evaluation script.
    
    Parses command-line arguments, loads model and test data, runs evaluation,
    and saves results to disk.
    
    Command-line Arguments:
        --model (required): Path to trained Keras model file (.h5)
        --data (required): Path to test data directory (with class subdirectories)
        --output (optional): Output directory for results. Defaults to "results/metrics"
    
    Exit Codes:
        0: Success
        1: Error (file not found, invalid model, etc.)
    
    Example:
        $ python scripts/evaluate.py --model models/nutriplot_model_v1.h5 --data data/processed/test
        Loading model: models/nutriplot_model_v1.h5
        Loading test data: data/processed/test
        Found 1702 images belonging to 3 classes.
        Evaluating model on test set...
        1702/1702 [█████] - 45s - loss: 0.0326 - accuracy: 0.9900
        
        Test Loss: 0.0326
        Test Accuracy: 0.9900 (99.00%)
        ==================================================
        CLASSIFICATION REPORT
        ==================================================
                              precision    recall  f1-score   support
        
                     Healthy       0.99      0.99      0.99       650
        Nitrogen Deficiency       0.99      0.99      0.99       525
       Potassium Deficiency       0.99      0.99      0.99       527
        
                    accuracy                           0.99      1702
                   macro avg       0.99      0.99      0.99      1702
                weighted avg       0.99      0.99      0.99      1702
        
        Confusion matrix saved to: results/metrics/confusion_matrix.png
        Metrics saved to: results/metrics/evaluation_metrics.json
    """
    parser = argparse.ArgumentParser(description="Evaluate trained model")
    parser.add_argument("--model", required=True, help="Path to trained model")
    parser.add_argument("--data", required=True, help="Path to test data directory")
    parser.add_argument("--output", default="results/metrics", help="Output directory")
    
    args = parser.parse_args()
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load model
    print(f"Loading model: {args.model}")
    model = tf.keras.models.load_model(args.model)
    
    # Load test data
    print(f"Loading test data: {args.data}")
    test_generator = load_test_data(args.data)
    
    # Evaluate
    evaluate_model(model, test_generator, output_dir)


if __name__ == "__main__":
    main()
