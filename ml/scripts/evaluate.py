"""
Model Evaluation Script

Evaluates trained model on test set and generates comprehensive metrics.

Usage:
    python scripts/evaluate.py --model models/nutriplot_model_v1.h5 --data data/processed/test

Outputs:
    - Accuracy, Loss
    - Confusion Matrix
    - Classification Report
    - Per-class metrics
    - Results saved to results/metrics/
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
    """Load test dataset"""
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
    """Evaluate model and generate metrics"""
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
