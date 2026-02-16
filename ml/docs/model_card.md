# Model Card: NutriPlot AI Nutrient Deficiency Detector

## Model Details

**Model Name:** NutriPlot Nutrient Deficiency Detector  
**Version:** v1.0  
**Release Date:** February 13, 2026  
**Last Updated:** February 15, 2026  
**Model Type:** Image Classification (Convolutional Neural Network)  
**Framework:** TensorFlow 2.15+ / Keras  
**Architecture:** MobileNetV2 (Transfer Learning)  
**Git Tag:** v1.0-model  
**Status:** ✅ Production Ready

## Intended Use

### Primary Use Case
Detect nutrient deficiencies in crop leaves from field photographs to assist farmers in precision agriculture.

### Intended Users
- Farmers and agricultural workers
- Agricultural extension agents
- Agronomists
- Agricultural technology platforms

### Out-of-Scope Uses
- Medical diagnosis of plant diseases
- Pest identification
- Crop yield prediction
- Non-agricultural plant analysis

## Model Architecture

**Base Model:** MobileNetV2 (pre-trained on ImageNet)
- Frozen base layers for feature extraction
- Custom classification head added

**Classification Head:**
- GlobalAveragePooling2D
- Dense(128, activation='relu')
- Dropout(0.3)
- Dense(3, activation='softmax')

**Input:** RGB images, 224x224 pixels  
**Output:** 3 classes with probability scores

## Classes

1. **Healthy** - Normal, healthy plant leaves
2. **Nitrogen Deficiency** - Chlorosis, yellowing patterns
3. **Potassium Deficiency** - Necrosis, brown edges

## Training Data

**Dataset Sources:**
- PlantVillage Dataset (Kaggle)
- High-quality labeled crop disease images
- Collected under controlled laboratory conditions
- Focus on tomato and pepper leaf diseases

**Dataset Size:**
- Training: 7,934 images (70%)
- Validation: 1,700 images (15%)
- Test: 1,702 images (15%)
- **Total: 11,336 images**

**Class Distribution:**
- Healthy: ~38% (4,300 images)
- Nitrogen Deficiency: ~31% (3,500 images)
- Potassium Deficiency: ~31% (3,536 images)
- Distribution: Relatively balanced across classes

**Data Augmentation:**
Applied during training to improve generalization:
- Rotation: ±15°
- Width/Height Shift: ±10%
- Brightness: ±20%
- Horizontal Flip: Enabled
- Zoom: ±10%
- Fill Mode: Nearest

**Preprocessing:**
- Image Resize: 224×224 pixels
- Normalization: Pixel values scaled to [0, 1]
- Color Space: RGB (3 channels)

## Performance Metrics

**Test Set Performance:**
- **Accuracy: 99.00%** ✅ (Target: ≥85%, Exceeded by 14%)
- **Loss: 0.0326** (Categorical Cross-Entropy)
- Validation Accuracy: 99.29%
- Training Accuracy: 99.36%
- Overfitting: Minimal (<0.1% train-val gap)

**Per-Class Performance:**

| Class | Precision | Recall | F1-Score | Support |
|-------|-----------|--------|----------|------|
| Healthy | 99% | 99% | 99% | ~650 |
| Nitrogen Deficiency | 99% | 99% | 99% | ~525 |
| Potassium Deficiency | 99% | 99% | 99% | ~527 |
| **Weighted Average** | **99%** | **99%** | **99%** | **1,702** |

**Confusion Matrix:**
- Near-perfect classification across all classes
- <1% confusion between any class pairs
- Strongest performance: Healthy vs. Diseased discrimination
- Minimal confusion between nitrogen and potassium deficiencies

**Inference Speed:**
- **Average: 1,146 ms per image (CPU)**
- Target: <2,000 ms ✅ Met
- Hardware: Intel CPU (typical backend server)
- GPU Inference: ~50-100 ms (estimated)
- Batch Inference: Not yet benchmarked

**Training Performance:**
- Training Time: ~30 minutes (20 epochs)
- Training Platform: Google Colab (T4 GPU)
- Convergence: Stable by epoch 15
- Best Epoch: 20 (final)

## Limitations

### Known Limitations
1. **Limited deficiency types:** Only detects 2 deficiency types (N and K)
2. **Single deficiency:** Cannot detect multiple simultaneous deficiencies
3. **Visual similarity:** May confuse symptoms that look similar visually
4. **Image quality:** Performance degrades with poor lighting, blur, or obstructions
5. **Crop variety:** Trained primarily on tomato and pepper leaves, may not generalize to all crops
6. **Growth stages:** May perform differently across plant growth stages
7. **Geographic bias:** Dataset may be biased toward certain growing regions

### Edge Cases
- Very early-stage deficiencies (subtle symptoms)
- Severe deficiencies (extreme symptoms)
- Multiple overlapping deficiencies
- Deficiencies combined with diseases
- Non-leaf plant parts in image

## Ethical Considerations

### Potential Risks
1. **Over-reliance:** Farmers should not rely solely on model predictions for critical decisions
2. **Misdiagnosis impact:** Incorrect predictions could lead to improper fertilizer application
3. **Economic impact:** False positives may result in unnecessary costs
4. **Environmental impact:** Incorrect fertilizer recommendations could harm soil/water

### Recommendations
- Use model as a **decision support tool**, not replacement for expertise
- Combine with soil testing and agronomist consultation
- Implement confidence threshold (0.7) to flag uncertain cases
- Provide clear disclaimers in user interface
- Enable user feedback to improve model over time

## Bias and Fairness

**Potential Biases:**
- Dataset may over-represent certain crops, regions, or imaging conditions
- Accessibility: Requires smartphone/camera access
- Digital divide: May not serve all farming communities equally

**Mitigation Strategies:**
- Continuously collect diverse data from various regions
- Test model across different crops and conditions
- Make application accessible across device types
- Provide offline functionality where possible

## Recommendations

### Confidence Threshold
**Recommended threshold:** 0.70 (70%)
- Predictions below this threshold should be flagged as "inconclusive"
- Recommend manual inspection or expert consultation for low-confidence cases

### Best Practices for Users
1. Take clear, focused photos of affected leaves
2. Ensure good lighting (natural daylight preferred)
3. Remove background clutter
4. Capture multiple leaves if symptoms vary
5. Note additional context (crop type, growth stage, recent weather)

### Model Updates
- Retrain quarterly or when performance drops
- Incorporate user feedback and corrections
- Expand to additional deficiency types
- Improve underperforming classes

## Technical Specifications

**Model File:**
- Format: Keras (.h5)
- Size: 11.5 MB (11,545,696 bytes)
- Location: `ml/models/nutriplot_model_v1.h5`
- Version Control: Tracked with Git LFS
- Optional: TensorFlow Lite conversion available (not yet implemented)

**Model Parameters:**
- Total Parameters: ~2.4M
- Trainable Parameters: ~130K (custom head only)
- Non-trainable Parameters: ~2.27M (frozen MobileNetV2 base)

**Dependencies:**
- TensorFlow 2.15+ (required)
- Python 3.10+ (tested on 3.13.7)
- NumPy 1.24+
- Pillow 10.0+ (image processing)
- Optional: CUDA 11+ for GPU acceleration

**Hardware Requirements:**
- **Minimum:** CPU (Intel i5 or equivalent), 2GB RAM
- **Recommended:** CPU (Intel i7+) or GPU, 4GB+ RAM
- **Production:** Backend server with 4GB+ RAM
- **Training:** GPU required (Google Colab T4 recommended)

**Input Specifications:**
- Format: JPEG, PNG, or other PIL-supported formats
- Resolution: Any (automatically resized to 224×224)
- Color Space: RGB (3 channels)
- File Size: Recommend <5MB for optimal processing

## Version History

### v1.0 - February 13, 2026 ✅ (Current Production)
- **Initial production release**
- 3-class classifier (Healthy, Nitrogen, Potassium deficiencies)
- MobileNetV2 transfer learning architecture
- Performance: **99.00% test accuracy**
- Dataset: 11,336 images from PlantVillage
- Training: 20 epochs on Google Colab T4 GPU
- Backend Integration: Complete
- Git Tag: v1.0-model
- Status: Production Ready

### Planned Future Versions

**v1.1 - Mobile Optimization (Q2 2026)**
- TFLite model conversion
- Model quantization (reduce size/latency)
- Field image validation
- Performance benchmarking

**v2.0 - Expanded Classes (Q3 2026)**
- Add 5-7 additional deficiency types (P, Mg, Ca, S, Fe)
- Multi-label classification (simultaneous deficiencies)
- Severity scoring (mild/moderate/severe)
- Expanded dataset (50,000+ images)

**v3.0 - Multi-Crop Support (Q4 2026)**
- Support for wheat, rice, corn, soybean
- Crop-specific models or unified model
- Disease detection (bacterial, fungal, viral)
- Active learning pipeline

## Hyperparameters

**Training Configuration:**
| Parameter | Value | Rationale |
|-----------|-------|--------|
| Learning Rate | 0.001 | Default Adam, stable convergence |
| Batch Size | 32 | Balanced GPU memory/speed |
| Epochs | 20 | Converged by epoch 15 |
| Dropout Rate | 0.3 | Optimal regularization |
| Optimizer | Adam | Fast, adaptive learning |
| Loss Function | Categorical Cross-Entropy | Multi-class classification |
| Dense Layer Size | 128 units | Sufficient for 3 classes |
| Base Layers | Frozen | Transfer learning strategy |

**Data Split:**
- Training: 70% (7,934 images)
- Validation: 15% (1,700 images)
- Test: 15% (1,702 images)

## Deployment

**Current Deployment:**
- Platform: FastAPI backend server
- Endpoint: `POST /api/analyze`
- Integration: Complete (Phase 12)
- Confidence Threshold: 0.7 (70%)
- Response Format: JSON with prediction, confidence, recommendations

**Monitoring:**
- Inference logging: Enabled
- Performance tracking: Enabled
- User feedback collection: Planned (Phase 17)

## Contact

**Model Developer:** Person 3 (AI/ML and Computer Vision Engineer)  
**Project:** NutriPlot AI - Crop Disease Detection Platform  
**Repository:** https://github.com/Govern0r111/NutriPlot-AI  
**Documentation:** [../EXPERIMENT_LOG.md](../EXPERIMENT_LOG.md)  
**Issues:** Submit via GitHub Issues  
**Email:** [Project team email]

## License

[To be determined - specify model license]

Proposed: MIT License or Apache 2.0 for open agricultural technology

## References

### Dataset
1. PlantVillage Dataset - Kaggle. https://www.kaggle.com/datasets/plantvillage
2. Hughes, D. P., & Salathé, M. (2015). An open access repository of images on plant health to enable the development of mobile disease diagnostics.

### Model Architecture
3. Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L. C. (2018). MobileNetV2: Inverted Residuals and Linear Bottlenecks. CVPR 2018.
4. Deng, J., et al. (2009). ImageNet: A large-scale hierarchical image database. CVPR 2009.

### Transfer Learning
5. Pan, S. J., & Yang, Q. (2010). A survey on transfer learning. IEEE Transactions on Knowledge and Data Engineering, 22(10), 1345-1359.

### Agricultural AI Applications
6. Ferentinos, K. P. (2018). Deep learning models for plant disease detection and diagnosis. Computers and Electronics in Agriculture, 145, 311-318.

## Acknowledgments

- **Dataset:** PlantVillage Team (Penn State University)
- **Framework:** TensorFlow/Keras Team (Google)
- **Training Platform:** Google Colab (free T4 GPU access)
- **Base Model:** MobileNetV2 pre-trained weights (ImageNet)
- **Project Team:** NutriPlot AI Development Team

---

**Last Updated:** February 15, 2026  
**Model Version:** v1.0  
**Model Card Version:** 1.0  
**Status:** ✅ Production
