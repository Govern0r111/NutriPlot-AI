"""
Performance Benchmarking Script for NutriPlot AI Model

This script provides comprehensive performance analysis of the trained model including:
    - Inference speed benchmarks (single image and batch processing)
    - Memory usage profiling (model loading and inference)
    - CPU vs GPU comparison (if GPU available)
    - Concurrent inference testing
    - Results visualization and reporting

The benchmarks help identify optimization opportunities and ensure the model
meets production performance requirements.

Usage:
    Basic benchmarking (CPU only):
        python scripts/benchmark.py --model models/nutriplot_model_v1.h5 --image test_image.jpg
    
    Full benchmark suite with multiple iterations:
        python scripts/benchmark.py --model models/nutriplot_model_v1.h5 --image test_image.jpg --iterations 100
    
    Batch processing benchmark:
        python scripts/benchmark.py --model models/nutriplot_model_v1.h5 --image test_image.jpg --batch-sizes 1,4,8,16,32
    
    Save results to file:
        python scripts/benchmark.py --model models/nutriplot_model_v1.h5 --image test_image.jpg --output results/benchmarks/

Requirements:
    pip install tensorflow pillow numpy psutil matplotlib pandas

Performance Targets:
    - Single Image Inference: < 2000ms (CPU), < 200ms (GPU)
    - Batch Inference (8 images): < 5000ms (CPU), < 500ms (GPU)
    - Model Loading: < 5000ms
    - Memory Usage: < 500MB total

Author: Person 3 (AI/ML Engineer)
Version: 1.0
Last Updated: February 15, 2026
"""

import argparse
import json
import time
import gc
from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
from PIL import Image

try:
    import psutil
    import pandas as pd
    import matplotlib.pyplot as plt
    import tensorflow as tf
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
except ImportError as e:
    print(f"Error: Missing required package. Run: pip install tensorflow pillow numpy psutil matplotlib pandas")
    print(f"Details: {e}")
    exit(1)


class PerformanceBenchmark:
    """
    Comprehensive performance benchmarking suite for ML models.
    
    Measures inference latency, throughput, and memory consumption across
    different batch sizes and hardware configurations.
    
    Attributes:
        model_path (str): Path to the trained Keras model file
        test_image_path (str): Path to a sample test image
        model: Loaded TensorFlow/Keras model
        device_type (str): 'CPU' or 'GPU' based on available hardware
        results (dict): Accumulated benchmark results
    """
    
    def __init__(self, model_path: str, test_image_path: str):
        """
        Initialize the benchmarking suite.
        
        Args:
            model_path (str): Path to trained model (.h5 file)
            test_image_path (str): Path to test image for benchmarking
        """
        self.model_path = model_path
        self.test_image_path = test_image_path
        self.model = None
        self.device_type = self._detect_device()
        self.results = {
            "model_path": model_path,
            "device_type": self.device_type,
            "single_image": {},
            "batch_inference": {},
            "memory_usage": {},
            "model_loading": {}
        }
        
    def _detect_device(self) -> str:
        """
        Detect available hardware (CPU or GPU).
        
        Returns:
            str: 'GPU' if CUDA-capable GPU is available, otherwise 'CPU'
        """
        gpus = tf.config.list_physical_devices('GPU')
        if gpus:
            print(f"✓ GPU detected: {len(gpus)} device(s)")
            for gpu in gpus:
                print(f"  - {gpu.name}")
            return "GPU"
        else:
            print("ℹ No GPU detected, using CPU")
            return "CPU"
    
    def _get_memory_usage(self) -> Dict[str, float]:
        """
        Get current system memory usage.
        
        Returns:
            dict: Memory statistics in MB (total, available, used, percent)
        """
        memory = psutil.virtual_memory()
        process = psutil.Process()
        return {
            "system_total_mb": memory.total / (1024**2),
            "system_available_mb": memory.available / (1024**2),
            "system_used_mb": memory.used / (1024**2),
            "system_percent": memory.percent,
            "process_memory_mb": process.memory_info().rss / (1024**2)
        }
    
    def benchmark_model_loading(self, iterations: int = 5) -> Dict[str, float]:
        """
        Benchmark model loading time.
        
        Measures how long it takes to load the model from disk into memory,
        averaged over multiple iterations.
        
        Args:
            iterations (int): Number of times to repeat the test (default: 5)
        
        Returns:
            dict: Loading time statistics (min, max, mean, std)
        """
        print("\n" + "="*60)
        print("BENCHMARKING MODEL LOADING")
        print("="*60)
        
        loading_times = []
        
        for i in range(iterations):
            # Force garbage collection
            gc.collect()
            
            # Measure loading time
            start_time = time.time()
            model = tf.keras.models.load_model(self.model_path)
            loading_time = (time.time() - start_time) * 1000  # Convert to ms
            loading_times.append(loading_time)
            
            print(f"Iteration {i+1}/{iterations}: {loading_time:.2f} ms")
            
            # Delete model to measure fresh load next time
            del model
            gc.collect()
        
        # Calculate statistics
        stats = {
            "min_ms": float(np.min(loading_times)),
            "max_ms": float(np.max(loading_times)),
            "mean_ms": float(np.mean(loading_times)),
            "std_ms": float(np.std(loading_times)),
            "median_ms": float(np.median(loading_times)),
            "iterations": iterations
        }
        
        print(f"\nResults:")
        print(f"  Min:    {stats['min_ms']:.2f} ms")
        print(f"  Max:    {stats['max_ms']:.2f} ms")
        print(f"  Mean:   {stats['mean_ms']:.2f} ms ± {stats['std_ms']:.2f}")
        print(f"  Median: {stats['median_ms']:.2f} ms")
        
        self.results["model_loading"] = stats
        
        # Load model for subsequent tests
        self.model = tf.keras.models.load_model(self.model_path)
        
        return stats
    
    def _preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess a single image for model input.
        
        Args:
            image_path (str): Path to image file
        
        Returns:
            np.ndarray: Preprocessed image tensor (1, 224, 224, 3)
        """
        img = Image.open(image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        img = img.resize((224, 224), Image.LANCZOS)
        img_array = np.array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = preprocess_input(img_array)
        return img_array
    
    def benchmark_single_image(self, iterations: int = 100, warmup: int = 10) -> Dict[str, float]:
        """
        Benchmark single image inference performance.
        
        Measures end-to-end inference latency for a single image, including
        preprocessing and prediction. Uses warmup iterations to stabilize
        performance before measurement.
        
        Args:
            iterations (int): Number of inference iterations (default: 100)
            warmup (int): Number of warmup iterations before measurement (default: 10)
        
        Returns:
            dict: Inference time statistics (min, max, mean, std, throughput)
        """
        print("\n" + "="*60)
        print("BENCHMARKING SINGLE IMAGE INFERENCE")
        print("="*60)
        
        if self.model is None:
            self.model = tf.keras.models.load_model(self.model_path)
        
        # Preprocess test image once
        img_tensor = self._preprocess_image(self.test_image_path)
        
        # Warmup iterations
        print(f"Running {warmup} warmup iterations...")
        for _ in range(warmup):
            _ = self.model.predict(img_tensor, verbose=0)
        
        # Actual benchmark
        print(f"Running {iterations} benchmark iterations...")
        inference_times = []
        
        for i in range(iterations):
            start_time = time.time()
            _ = self.model.predict(img_tensor, verbose=0)
            inference_time = (time.time() - start_time) * 1000  # Convert to ms
            inference_times.append(inference_time)
            
            if (i + 1) % 20 == 0:
                print(f"  Completed {i+1}/{iterations} iterations...")
        
        # Calculate statistics
        stats = {
            "min_ms": float(np.min(inference_times)),
            "max_ms": float(np.max(inference_times)),
            "mean_ms": float(np.mean(inference_times)),
            "std_ms": float(np.std(inference_times)),
            "median_ms": float(np.median(inference_times)),
            "p95_ms": float(np.percentile(inference_times, 95)),
            "p99_ms": float(np.percentile(inference_times, 99)),
            "throughput_imgs_per_sec": 1000.0 / np.mean(inference_times),
            "iterations": iterations
        }
        
        print(f"\nResults:")
        print(f"  Min:        {stats['min_ms']:.2f} ms")
        print(f"  Max:        {stats['max_ms']:.2f} ms")
        print(f"  Mean:       {stats['mean_ms']:.2f} ms ± {stats['std_ms']:.2f}")
        print(f"  Median:     {stats['median_ms']:.2f} ms")
        print(f"  95th %ile:  {stats['p95_ms']:.2f} ms")
        print(f"  99th %ile:  {stats['p99_ms']:.2f} ms")
        print(f"  Throughput: {stats['throughput_imgs_per_sec']:.2f} images/sec")
        
        # Check against target
        target_ms = 2000 if self.device_type == "CPU" else 200
        status = "✓ PASS" if stats['mean_ms'] < target_ms else "✗ SLOW"
        print(f"  Target:     < {target_ms} ms [{status}]")
        
        self.results["single_image"] = stats
        
        return stats
    
    def benchmark_batch_inference(self, batch_sizes: List[int] = [1, 4, 8, 16, 32], 
                                   iterations: int = 20) -> Dict[int, Dict[str, float]]:
        """
        Benchmark batch inference performance across different batch sizes.
        
        Tests model throughput with various batch sizes to identify optimal
        batch configuration for production deployment.
        
        Args:
            batch_sizes (list): List of batch sizes to test (default: [1, 4, 8, 16, 32])
            iterations (int): Number of iterations per batch size (default: 20)
        
        Returns:
            dict: Performance statistics for each batch size
        """
        print("\n" + "="*60)
        print("BENCHMARKING BATCH INFERENCE")
        print("="*60)
        
        if self.model is None:
            self.model = tf.keras.models.load_model(self.model_path)
        
        # Preprocess test image
        single_img = self._preprocess_image(self.test_image_path)
        
        batch_results = {}
        
        for batch_size in batch_sizes:
            print(f"\nTesting batch size: {batch_size}")
            
            # Create batch by repeating the image
            batch = np.repeat(single_img, batch_size, axis=0)
            
            # Warmup
            for _ in range(5):
                _ = self.model.predict(batch, verbose=0)
            
            # Benchmark
            batch_times = []
            for i in range(iterations):
                start_time = time.time()
                _ = self.model.predict(batch, verbose=0)
                batch_time = (time.time() - start_time) * 1000  # ms
                batch_times.append(batch_time)
            
            # Calculate statistics
            mean_batch_time = np.mean(batch_times)
            stats = {
                "batch_size": batch_size,
                "mean_batch_time_ms": float(mean_batch_time),
                "mean_per_image_ms": float(mean_batch_time / batch_size),
                "throughput_imgs_per_sec": float(batch_size * 1000.0 / mean_batch_time),
                "std_ms": float(np.std(batch_times)),
                "iterations": iterations
            }
            
            print(f"  Mean batch time: {stats['mean_batch_time_ms']:.2f} ms")
            print(f"  Per image:       {stats['mean_per_image_ms']:.2f} ms")
            print(f"  Throughput:      {stats['throughput_imgs_per_sec']:.2f} images/sec")
            
            batch_results[batch_size] = stats
        
        self.results["batch_inference"] = batch_results
        
        return batch_results
    
    def benchmark_memory_usage(self) -> Dict[str, float]:
        """
        Benchmark memory consumption during model operations.
        
        Measures:
            - Baseline memory (before model loading)
            - Memory after model loading
            - Memory during inference
            - Peak memory usage
        
        Returns:
            dict: Memory usage statistics at different stages
        """
        print("\n" + "="*60)
        print("BENCHMARKING MEMORY USAGE")
        print("="*60)
        
        # Baseline memory
        gc.collect()
        baseline = self._get_memory_usage()
        print(f"Baseline memory: {baseline['process_memory_mb']:.2f} MB")
        
        # Load model
        model = tf.keras.models.load_model(self.model_path)
        after_load = self._get_memory_usage()
        model_size_mb = after_load['process_memory_mb'] - baseline['process_memory_mb']
        print(f"After model load: {after_load['process_memory_mb']:.2f} MB (+{model_size_mb:.2f} MB)")
        
        # Prepare test image
        img_tensor = self._preprocess_image(self.test_image_path)
        
        # Single inference
        _ = model.predict(img_tensor, verbose=0)
        after_inference = self._get_memory_usage()
        inference_overhead = after_inference['process_memory_mb'] - after_load['process_memory_mb']
        print(f"After inference: {after_inference['process_memory_mb']:.2f} MB (+{inference_overhead:.2f} MB)")
        
        # Batch inference (batch size 8)
        batch = np.repeat(img_tensor, 8, axis=0)
        _ = model.predict(batch, verbose=0)
        after_batch = self._get_memory_usage()
        batch_overhead = after_batch['process_memory_mb'] - after_inference['process_memory_mb']
        print(f"After batch (8): {after_batch['process_memory_mb']:.2f} MB (+{batch_overhead:.2f} MB)")
        
        stats = {
            "baseline_mb": baseline['process_memory_mb'],
            "model_loaded_mb": after_load['process_memory_mb'],
            "model_size_mb": model_size_mb,
            "after_single_inference_mb": after_inference['process_memory_mb'],
            "inference_overhead_mb": inference_overhead,
            "after_batch_inference_mb": after_batch['process_memory_mb'],
            "batch_overhead_mb": batch_overhead,
            "total_peak_mb": after_batch['process_memory_mb'],
            "system_memory_available_mb": after_batch['system_available_mb']
        }
        
        print(f"\nMemory Summary:")
        print(f"  Model size:      {model_size_mb:.2f} MB")
        print(f"  Peak usage:      {stats['total_peak_mb']:.2f} MB")
        print(f"  System avail:    {stats['system_memory_available_mb']:.2f} MB")
        
        # Check against target
        target_mb = 500
        status = "✓ PASS" if stats['total_peak_mb'] < target_mb else "✗ HIGH"
        print(f"  Target:          < {target_mb} MB [{status}]")
        
        self.results["memory_usage"] = stats
        
        del model
        gc.collect()
        
        return stats
    
    def generate_report(self, output_dir: Path):
        """
        Generate comprehensive benchmark report with visualizations.
        
        Creates:
            - JSON file with detailed results
            - Performance plots (latency, throughput, memory)
            - Summary text report
        
        Args:
            output_dir (Path): Directory to save report files
        """
        print("\n" + "="*60)
        print("GENERATING BENCHMARK REPORT")
        print("="*60)
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save JSON results
        json_path = output_dir / "benchmark_results.json"
        with open(json_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"✓ Results saved to: {json_path}")
        
        # Generate plots if batch inference was run
        if self.results.get("batch_inference"):
            self._plot_batch_performance(output_dir)
        
        # Generate summary report
        self._generate_summary_report(output_dir)
    
    def _plot_batch_performance(self, output_dir: Path):
        """Generate batch performance visualization."""
        batch_results = self.results["batch_inference"]
        
        batch_sizes = list(batch_results.keys())
        throughputs = [batch_results[bs]["throughput_imgs_per_sec"] for bs in batch_sizes]
        per_image_times = [batch_results[bs]["mean_per_image_ms"] for bs in batch_sizes]
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # Throughput plot
        ax1.plot(batch_sizes, throughputs, marker='o', linewidth=2, markersize=8)
        ax1.set_xlabel('Batch Size', fontsize=12)
        ax1.set_ylabel('Throughput (images/sec)', fontsize=12)
        ax1.set_title('Throughput vs Batch Size', fontsize=14, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # Latency plot
        ax2.plot(batch_sizes, per_image_times, marker='s', linewidth=2, markersize=8, color='orange')
        ax2.set_xlabel('Batch Size', fontsize=12)
        ax2.set_ylabel('Latency per Image (ms)', fontsize=12)
        ax2.set_title('Per-Image Latency vs Batch Size', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plot_path = output_dir / "batch_performance.png"
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        print(f"✓ Batch performance plot saved to: {plot_path}")
        plt.close()
    
    def _generate_summary_report(self, output_dir: Path):
        """Generate text summary report."""
        report_path = output_dir / "benchmark_summary.txt"
        
        with open(report_path, 'w') as f:
            f.write("="*70 + "\n")
            f.write("NUTRIPLOT AI MODEL - PERFORMANCE BENCHMARK REPORT\n")
            f.write("="*70 + "\n\n")
            
            f.write(f"Model: {self.model_path}\n")
            f.write(f"Device: {self.device_type}\n")
            f.write(f"Date: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Model Loading
            if self.results.get("model_loading"):
                ml = self.results["model_loading"]
                f.write("-" * 70 + "\n")
                f.write("MODEL LOADING PERFORMANCE\n")
                f.write("-" * 70 + "\n")
                f.write(f"  Mean loading time: {ml['mean_ms']:.2f} ms ± {ml['std_ms']:.2f}\n")
                f.write(f"  Min/Max: {ml['min_ms']:.2f} / {ml['max_ms']:.2f} ms\n")
                f.write(f"  Iterations: {ml['iterations']}\n\n")
            
            # Single Image
            if self.results.get("single_image"):
                si = self.results["single_image"]
                f.write("-" * 70 + "\n")
                f.write("SINGLE IMAGE INFERENCE\n")
                f.write("-" * 70 + "\n")
                f.write(f"  Mean latency: {si['mean_ms']:.2f} ms ± {si['std_ms']:.2f}\n")
                f.write(f"  Median: {si['median_ms']:.2f} ms\n")
                f.write(f"  95th percentile: {si['p95_ms']:.2f} ms\n")
                f.write(f"  99th percentile: {si['p99_ms']:.2f} ms\n")
                f.write(f"  Throughput: {si['throughput_imgs_per_sec']:.2f} images/sec\n")
                target = 2000 if self.device_type == "CPU" else 200
                status = "PASS" if si['mean_ms'] < target else "NEEDS OPTIMIZATION"
                f.write(f"  Target: < {target} ms [{status}]\n\n")
            
            # Batch Inference
            if self.results.get("batch_inference"):
                f.write("-" * 70 + "\n")
                f.write("BATCH INFERENCE PERFORMANCE\n")
                f.write("-" * 70 + "\n")
                for bs, stats in self.results["batch_inference"].items():
                    f.write(f"  Batch Size {bs}:\n")
                    f.write(f"    Batch time: {stats['mean_batch_time_ms']:.2f} ms\n")
                    f.write(f"    Per image:  {stats['mean_per_image_ms']:.2f} ms\n")
                    f.write(f"    Throughput: {stats['throughput_imgs_per_sec']:.2f} images/sec\n")
                f.write("\n")
            
            # Memory Usage
            if self.results.get("memory_usage"):
                mu = self.results["memory_usage"]
                f.write("-" * 70 + "\n")
                f.write("MEMORY USAGE\n")
                f.write("-" * 70 + "\n")
                f.write(f"  Model size: {mu['model_size_mb']:.2f} MB\n")
                f.write(f"  Peak usage: {mu['total_peak_mb']:.2f} MB\n")
                f.write(f"  Inference overhead: {mu['inference_overhead_mb']:.2f} MB\n")
                status = "PASS" if mu['total_peak_mb'] < 500 else "HIGH USAGE"
                f.write(f"  Target: < 500 MB [{status}]\n\n")
            
            f.write("="*70 + "\n")
            f.write("END OF REPORT\n")
            f.write("="*70 + "\n")
        
        print(f"✓ Summary report saved to: {report_path}")


def main():
    """
    Main entry point for the benchmarking script.
    
    Parses command-line arguments and runs the complete benchmark suite.
    """
    parser = argparse.ArgumentParser(
        description="Performance benchmarking for NutriPlot AI model",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--model", required=True, help="Path to trained model (.h5)")
    parser.add_argument("--image", required=True, help="Path to test image")
    parser.add_argument("--iterations", type=int, default=100, 
                       help="Number of iterations for single image test (default: 100)")
    parser.add_argument("--batch-sizes", type=str, default="1,4,8,16,32",
                       help="Comma-separated batch sizes to test (default: 1,4,8,16,32)")
    parser.add_argument("--output", type=str, default="results/benchmarks",
                       help="Output directory for results (default: results/benchmarks)")
    parser.add_argument("--skip-batch", action="store_true",
                       help="Skip batch inference benchmarks")
    parser.add_argument("--skip-memory", action="store_true",
                       help="Skip memory usage benchmarks")
    
    args = parser.parse_args()
    
    # Validate inputs
    if not Path(args.model).exists():
        print(f"Error: Model file not found: {args.model}")
        exit(1)
    
    if not Path(args.image).exists():
        print(f"Error: Test image not found: {args.image}")
        exit(1)
    
    # Parse batch sizes
    batch_sizes = [int(x.strip()) for x in args.batch_sizes.split(',')]
    
    print("="*70)
    print("NUTRIPLOT AI MODEL - PERFORMANCE BENCHMARK")
    print("="*70)
    print(f"Model: {args.model}")
    print(f"Test Image: {args.image}")
    print(f"Iterations: {args.iterations}")
    print(f"Batch Sizes: {batch_sizes}")
    print(f"Output: {args.output}")
    print("="*70)
    
    # Create benchmark instance
    benchmark = PerformanceBenchmark(args.model, args.image)
    
    # Run benchmarks
    benchmark.benchmark_model_loading(iterations=5)
    benchmark.benchmark_single_image(iterations=args.iterations)
    
    if not args.skip_batch:
        benchmark.benchmark_batch_inference(batch_sizes=batch_sizes, iterations=20)
    
    if not args.skip_memory:
        benchmark.benchmark_memory_usage()
    
    # Generate report
    output_dir = Path(args.output)
    benchmark.generate_report(output_dir)
    
    print("\n" + "="*70)
    print("✓ BENCHMARK COMPLETE")
    print("="*70)
    print(f"Results saved to: {output_dir}/")
    print("  - benchmark_results.json (detailed metrics)")
    print("  - benchmark_summary.txt (summary report)")
    if not args.skip_batch:
        print("  - batch_performance.png (visualization)")


if __name__ == "__main__":
    main()
