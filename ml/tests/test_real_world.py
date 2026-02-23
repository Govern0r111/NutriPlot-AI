"""
Real-World Testing Framework for ML Model

Provides tools for testing the model with:
- Real farmer images (when available)
- Expert agronomist validation
- Comparison against ground truth
- Failure pattern analysis
- Performance metrics collection

Phase: 19.3 (Real-World Testing)
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import sys

# Import inference module
ml_dir = Path(__file__).parent.parent
sys.path.insert(0, str(ml_dir / "scripts"))

try:
    from inference import predict, CLASS_LABELS
except ImportError:
    print("Warning: Inference module not available")
    predict = None
    CLASS_LABELS = {}


# ============================================================================
# Data Structures
# ============================================================================

@dataclass
class GroundTruth:
    """Ground truth annotation for an image"""
    image_path: str
    true_deficiency: str
    severity: Optional[str] = None  # Mild, Moderate, Severe
    annotator: Optional[str] = None
    confidence: Optional[float] = None  # Expert confidence 0-1
    notes: Optional[str] = None


@dataclass
class PredictionResult:
    """Model prediction result"""
    image_path: str
    predicted_deficiency: str
    predicted_confidence: float
    is_conclusive: bool
    all_probabilities: Dict[str, float]
    inference_time_ms: Optional[float] = None


@dataclass
class ValidationResult:
    """Validation result comparing prediction to ground truth"""
    image_path: str
    true_deficiency: str
    predicted_deficiency: str
    is_correct: bool
    true_confidence: Optional[float]
    predicted_confidence: float
    confidence_delta: Optional[float]
    severity: Optional[str]
    error_type: Optional[str]  # "misclassification", "low_confidence", etc.
    notes: Optional[str] = None


# ============================================================================
# Real-World Testing Class
# ============================================================================

class RealWorldTester:
    """
    Framework for testing ML model with real-world data
    
    Features:
    - Load ground truth annotations
    - Run batch predictions
    - Compare predictions to ground truth
    - Calculate accuracy metrics
    - Identify failure patterns
    - Generate validation reports
    """
    
    def __init__(self, model_path: str):
        """
        Initialize real-world tester
        
        Args:
            model_path: Path to trained model file
        """
        self.model_path = model_path
        self.ground_truths: List[GroundTruth] = []
        self.predictions: List[PredictionResult] = []
        self.validations: List[ValidationResult] = []
    
    def load_ground_truth(self, json_path: str) -> int:
        """
        Load ground truth annotations from JSON file
        
        Expected JSON format:
        [
            {
                "image_path": "path/to/image.jpg",
                "true_deficiency": "Nitrogen Deficiency",
                "severity": "Moderate",
                "annotator": "Dr. Smith",
                "confidence": 0.9,
                "notes": "Clear chlorosis pattern"
            },
            ...
        ]
        
        Args:
            json_path: Path to ground truth JSON file
            
        Returns:
            Number of ground truth entries loaded
        """
        with open(json_path, 'r') as f:
            data = json.load(f)
        
        self.ground_truths = [GroundTruth(**item) for item in data]
        
        print(f"✅ Loaded {len(self.ground_truths)} ground truth annotations")
        
        return len(self.ground_truths)
    
    def run_predictions(self, verbose: bool = True) -> int:
        """
        Run predictions on all ground truth images
        
        Args:
            verbose: Whether to print progress
            
        Returns:
            Number of successful predictions
        """
        if not predict:
            raise ImportError("Inference module not available")
        
        self.predictions = []
        successful = 0
        
        for i, gt in enumerate(self.ground_truths):
            if verbose:
                print(f"  [{i+1}/{len(self.ground_truths)}] Predicting {Path(gt.image_path).name}...", end='')
            
            try:
                result = predict(gt.image_path, self.model_path)
                
                pred = PredictionResult(
                    image_path=gt.image_path,
                    predicted_deficiency=result['predicted_label'],
                    predicted_confidence=result['confidence'],
                    is_conclusive=result['is_conclusive'],
                    all_probabilities=result['all_probabilities']
                )
                
                self.predictions.append(pred)
                successful += 1
                
                if verbose:
                    print(f" ✅ {pred.predicted_deficiency} ({pred.predicted_confidence:.2%})")
                
            except Exception as e:
                if verbose:
                    print(f" ❌ Error: {e}")
        
        print(f"\n✅ Completed {successful}/{len(self.ground_truths)} predictions")
        
        return successful
    
    def validate_predictions(self) -> Dict[str, Any]:
        """
        Compare predictions to ground truth and calculate metrics
        
        Returns:
            Dictionary with validation metrics
        """
        self.validations = []
        
        for gt, pred in zip(self.ground_truths, self.predictions):
            is_correct = gt.true_deficiency == pred.predicted_deficiency
            
            confidence_delta = None
            if gt.confidence is not None:
                confidence_delta = pred.predicted_confidence - gt.confidence
            
            # Determine error type
            error_type = None
            if not is_correct:
                error_type = "misclassification"
            elif not pred.is_conclusive:
                error_type = "low_confidence"
            
            validation = ValidationResult(
                image_path=gt.image_path,
                true_deficiency=gt.true_deficiency,
                predicted_deficiency=pred.predicted_deficiency,
                is_correct=is_correct,
                true_confidence=gt.confidence,
                predicted_confidence=pred.predicted_confidence,
                confidence_delta=confidence_delta,
                severity=gt.severity,
                error_type=error_type
            )
            
            self.validations.append(validation)
        
        # Calculate metrics
        metrics = self._calculate_metrics()
        
        return metrics
    
    def _calculate_metrics(self) -> Dict[str, Any]:
        """Calculate validation metrics"""
        total = len(self.validations)
        
        if total == 0:
            return {}
        
        correct = sum(1 for v in self.validations if v.is_correct)
        accuracy = correct / total
        
        conclusive = sum(1 for v in self.validations if v.is_conclusive)
        conclusive_rate = conclusive / total
        
        # Per-class accuracy
        per_class_accuracy = {}
        for deficiency in set(v.true_deficiency for v in self.validations):
            class_validations = [v for v in self.validations if v.true_deficiency == deficiency]
            class_correct = sum(1 for v in class_validations if v.is_correct)
            per_class_accuracy[deficiency] = class_correct / len(class_validations)
        
        # Per-severity accuracy (if available)
        per_severity_accuracy = {}
        for severity in set(v.severity for v in self.validations if v.severity):
            sev_validations = [v for v in self.validations if v.severity == severity]
            sev_correct = sum(1 for v in sev_validations if v.is_correct)
            per_severity_accuracy[severity] = sev_correct / len(sev_validations)
        
        # Confidence analysis
        avg_confidence = sum(v.predicted_confidence for v in self.validations) / total
        avg_confidence_correct = sum(v.predicted_confidence for v in self.validations if v.is_correct) / max(correct, 1)
        avg_confidence_incorrect = sum(v.predicted_confidence for v in self.validations if not v.is_correct) / max(total - correct, 1)
        
        metrics = {
            'total_images': total,
            'correct_predictions': correct,
            'accuracy': accuracy,
            'conclusive_rate': conclusive_rate,
            'per_class_accuracy': per_class_accuracy,
            'per_severity_accuracy': per_severity_accuracy,
            'avg_confidence': avg_confidence,
            'avg_confidence_correct': avg_confidence_correct,
            'avg_confidence_incorrect': avg_confidence_incorrect,
        }
        
        return metrics
    
    def analyze_failure_patterns(self) -> Dict[str, Any]:
        """
        Analyze patterns in prediction failures
        
        Returns:
            Dictionary with failure pattern analysis
        """
        failures = [v for v in self.validations if not v.is_correct]
        
        if not failures:
            return {'total_failures': 0, 'message': 'No failures to analyze!'}
        
        # Confusion matrix data
        confusion_pairs = {}
        for v in failures:
            pair = (v.true_deficiency, v.predicted_deficiency)
            confusion_pairs[pair] = confusion_pairs.get(pair, 0) + 1
        
        # Most common confusions
        top_confusions = sorted(confusion_pairs.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Failure by severity
        failure_by_severity = {}
        for v in failures:
            if v.severity:
                failure_by_severity[v.severity] = failure_by_severity.get(v.severity, 0) + 1
        
        # Low confidence failures
        low_confidence_failures = sum(1 for v in failures if v.predicted_confidence < 0.7)
        
        analysis = {
            'total_failures': len(failures),
            'failure_rate': len(failures) / len(self.validations),
            'top_confusion_pairs': [
                {
                    'true': true_def,
                    'predicted': pred_def,
                    'count': count,
                    'examples': [v.image_path for v in failures if v.true_deficiency == true_def and v.predicted_deficiency == pred_def][:3]
                }
                for (true_def, pred_def), count in top_confusions
            ],
            'failure_by_severity': failure_by_severity,
            'low_confidence_failures': low_confidence_failures,
            'low_confidence_failure_rate': low_confidence_failures / len(failures) if failures else 0
        }
        
        return analysis
    
    def generate_report(self, output_path: str) -> None:
        """
        Generate comprehensive validation report
        
        Args:
            output_path: Path to save JSON report
        """
        metrics = self._calculate_metrics()
        failure_analysis = self.analyze_failure_patterns()
        
        report = {
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'model_path': self.model_path,
                'total_images': len(self.ground_truths),
            },
            'metrics': metrics,
            'failure_analysis': failure_analysis,
            'validations': [asdict(v) for v in self.validations]
        }
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✅ Report saved to: {output_path}")
    
    def print_summary(self) -> None:
        """Print validation summary to console"""
        metrics = self._calculate_metrics()
        failure_analysis = self.analyze_failure_patterns()
        
        print("\n" + "=" * 70)
        print("REAL-WORLD VALIDATION SUMMARY")
        print("=" * 70)
        
        print(f"\n📊 Overall Metrics:")
        print(f"  Total images: {metrics.get('total_images', 0)}")
        print(f"  Correct predictions: {metrics.get('correct_predictions', 0)}")
        print(f"  Accuracy: {metrics.get('accuracy', 0):.2%}")
        print(f"  Conclusive rate: {metrics.get('conclusive_rate', 0):.2%}")
        
        print(f"\n📈 Confidence Analysis:")
        print(f"  Average confidence: {metrics.get('avg_confidence', 0):.2%}")
        print(f"  Avg confidence (correct): {metrics.get('avg_confidence_correct', 0):.2%}")
        print(f"  Avg confidence (incorrect): {metrics.get('avg_confidence_incorrect', 0):.2%}")
        
        print(f"\n🎯 Per-Class Accuracy:")
        for deficiency, acc in metrics.get('per_class_accuracy', {}).items():
            print(f"  {deficiency:30s} {acc:.2%}")
        
        if metrics.get('per_severity_accuracy'):
            print(f"\n⚠️  Per-Severity Accuracy:")
            for severity, acc in metrics.get('per_severity_accuracy', {}).items():
                print(f"  {severity:20s} {acc:.2%}")
        
        if failure_analysis.get('total_failures', 0) > 0:
            print(f"\n❌ Failure Analysis:")
            print(f"  Total failures: {failure_analysis['total_failures']}")
            print(f"  Failure rate: {failure_analysis['failure_rate']:.2%}")
            print(f"  Low confidence failures: {failure_analysis['low_confidence_failures']}")
            
            print(f"\n🔀 Top Confusion Pairs:")
            for conf in failure_analysis.get('top_confusion_pairs', [])[:3]:
                print(f"  {conf['true']} → {conf['predicted']} ({conf['count']} times)")
        
        print("\n" + "=" * 70)


# ============================================================================
# Command-Line Interface
# ============================================================================

def main():
    """Command-line interface for real-world testing"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Real-World ML Model Validation")
    parser.add_argument('--model', required=True, help='Path to model file (.h5)')
    parser.add_argument('--ground-truth', required=True, help='Path to ground truth JSON file')
    parser.add_argument('--output', default='validation_report.json', help='Output report path')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    print("\n" + "=" * 70)
    print("REAL-WORLD MODEL VALIDATION")
    print("=" * 70)
    
    # Initialize tester
    tester = RealWorldTester(args.model)
    
    # Load ground truth
    print(f"\n📄 Loading ground truth from: {args.ground_truth}")
    tester.load_ground_truth(args.ground_truth)
    
    # Run predictions
    print(f"\n🔮 Running predictions...")
    tester.run_predictions(verbose=args.verbose)
    
    # Validate
    print(f"\n✅ Validating predictions...")
    tester.validate_predictions()
    
    # Print summary
    tester.print_summary()
    
    # Generate report
    tester.generate_report(args.output)
    
    print("\n✅ Validation complete!\n")


# ============================================================================
# Helper Functions
# ============================================================================

def create_ground_truth_template(output_path: str, image_dir: str) -> None:
    """
    Create a ground truth template JSON file
    
    Args:
        output_path: Path to save template
        image_dir: Directory containing images to annotate
    """
    from pathlib import Path
    
    image_paths = list(Path(image_dir).glob('*.jpg')) + list(Path(image_dir).glob('*.png'))
    
    template = []
    for img_path in image_paths:
        template.append({
            "image_path": str(img_path),
            "true_deficiency": "UNKNOWN",  # TO BE ANNOTATED
            "severity": None,  # Optional: Mild, Moderate, Severe
            "annotator": "ANNOTATOR_NAME",
            "confidence": 1.0,
            "notes": ""
        })
    
    with open(output_path, 'w') as f:
        json.dump(template, f, indent=2)
    
    print(f"✅ Created ground truth template with {len(template)} images")
    print(f"   Saved to: {output_path}")
    print(f"\n📝 Next steps:")
    print(f"   1. Open {output_path}")
    print(f"   2. Replace 'UNKNOWN' with actual deficiency labels")
    print(f"   3. Add severity levels (optional)")
    print(f"   4. Run validation: python test_real_world.py --ground-truth {output_path}")


if __name__ == "__main__":
    main()
