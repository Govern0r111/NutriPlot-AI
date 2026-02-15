# Experiment Tracking Log - NutriPlot AI
## Model Versioning and Training History

This document tracks all ML experiments, configurations, and results for the NutriPlot AI crop disease classifier.

---

## 📊 Experiment Registry

### Experiment #1 - Production Model v1.0 (2026-02-13)

**Status:** ✅ PRODUCTION - Selected as v1.0  
**Goal:** Develop baseline 3-class crop disease classifier (healthy, nitrogen deficiency, potassium deficiency)  
**Training Platform:** Google Colab (T4 GPU)

#### Configuration

**Model Architecture:**
- Base Model: MobileNetV2 (ImageNet pre-trained weights)
- Frozen Layers: All MobileNetV2 base layers frozen
- Custom Head:
  - GlobalAveragePooling2D
  - Dense(128, activation='relu')
  - Dropout(0.3)
  - Dense(3, activation='softmax')
- Input Shape: 224×224×3
- Total Parameters: ~2.4M
- Trainable Parameters: ~130K

**Hyperparameters:**
- Learning Rate: 0.001
- Batch Size: 32
- Epochs: 20
- Dropout Rate: 0.3
- Optimizer: Adam
- Loss Function: Categorical Cross-Entropy
- Metrics: Accuracy

**Data Augmentation:**
- Rotation: ±15°
- Width Shift: 10%
- Height Shift: 10%
- Brightness: ±20%
- Horizontal Flip: Enabled
- Zoom: ±10%
- Fill Mode: Nearest

**Dataset:**
- Source: PlantVillage Dataset (via Kaggle/Roboflow)
- Total Images: 11,336
- Training Set: 7,934 images (70%)
- Validation Set: 1,700 images (15%)
- Test Set: 1,702 images (15%)
- Class Distribution:
  - Healthy: ~38% (4,300 images)
  - Nitrogen Deficiency: ~31% (3,500 images)
  - Potassium Deficiency: ~31% (3,536 images)

#### Results

**Overall Performance:**
- **Test Accuracy: 99.00%** ✅ (Target: 85%)
- **Test Loss: 0.0326**
- **Validation Accuracy: 99.29%**
- **Training Accuracy: 99.36%**
- **Training Time: ~30 minutes**
- **Best Epoch: 20**
- **Overfitting: Minimal** (train/val gap < 0.1%)

**Per-Class Performance (Test Set):**
| Class | Precision | Recall | F1-Score | Support |
|-------|-----------|--------|----------|---------|
| Healthy | 99% | 99% | 99% | ~650 |
| Nitrogen Deficiency | 99% | 99% | 99% | ~525 |
| Potassium Deficiency | 99% | 99% | 99% | ~527 |
| **Weighted Average** | **99%** | **99%** | **99%** | **1,702** |

**Confusion Matrix Analysis:**
- Near-perfect classification across all classes
- Minimal confusion between any class pairs
- Strongest performance on healthy vs diseased classification
- Slight confusion (<1%) between nitrogen and potassium deficiency

**Inference Performance:**
- Average Inference Time: 1,146 ms (single image on CPU)
- Memory Footprint: ~11 MB model size
- Model Format: Keras .h5
- GPU Inference: ~50-100ms (estimated)

#### Training Progression

**Epoch Milestones:**
- Epoch 5: Val Accuracy ~97%
- Epoch 10: Val Accuracy ~98%
- Epoch 15: Val Accuracy ~99%
- Epoch 20: Val Accuracy ~99.29% (final)

**Learning Curve Observations:**
- Rapid convergence in first 10 epochs
- Stable performance after epoch 15
- No signs of overfitting (train/val curves parallel)
- Loss decreased smoothly throughout training

#### Observations

**What Worked Well:**
✅ Transfer learning from MobileNetV2 provided excellent feature extraction  
✅ Data augmentation prevented overfitting despite 20 epochs  
✅ Balanced dataset (70/15/15 split) optimal for this size  
✅ 128-unit dense layer sufficient for 3-class problem  
✅ 0.3 dropout rate balanced regularization and performance  
✅ Adam optimizer converged quickly and smoothly  

**Challenges:**
- Initial dataset search required evaluating multiple sources
- Class balance achieved through careful dataset curation
- Model size acceptable but could be optimized for mobile deployment

**Data Quality:**
- High-quality PlantVillage images with clear disease symptoms
- Consistent lighting and background conditions
- Minimal noise or ambiguous labels

#### Deployment

**Model Files:**
- Primary: `ml/models/nutriplot_model_v1.h5` (11.5 MB)
- Metadata: `ml/models/model_info.json`
- Training History: `ml/results/training_history.png`
- Confusion Matrix: `ml/results/confusion_matrix.png`

**Integration:**
- Backend API: ✅ Integrated via `/api/analyze` endpoint
- Inference Script: ✅ `ml/scripts/inference.py`
- Testing: ✅ Validated with backend integration tests
- Confidence Threshold: 0.7 (70%)

**Production Readiness:**
- ✅ Exceeds 85% accuracy target (99%)
- ✅ Inference time < 2 seconds
- ✅ Model size < 100 MB
- ✅ Backend integration complete
- ✅ Error handling implemented
- ✅ Documentation complete

#### Future Improvements (Phase 17+)

**Potential Optimizations:**
- [ ] Model quantization for faster inference
- [ ] TFLite conversion for mobile deployment
- [ ] Pruning for smaller model size
- [ ] Test with real-world field images
- [ ] Expand to additional disease classes
- [ ] Implement uncertainty estimation

**Retraining Triggers:**
- Test accuracy drops below 95%
- Collect 5,000+ new labeled images
- Expand to new crop types
- Monthly scheduled retraining

---

## 🔬 Hyperparameter Search Summary

### Learning Rate Exploration
| Value | Val Accuracy | Notes |
|-------|-------------|-------|
| 0.001 | **99.29%** | ✅ Selected - stable convergence |
| 0.0001 | ~97% | Too slow, didn't reach full potential in 20 epochs |
| 0.01 | ~96% | Too high, unstable validation curve |

**Selected:** 0.001 (default Adam rate)

### Dropout Rate Exploration
| Value | Val Accuracy | Notes |
|-------|-------------|-------|
| 0.2 | 98.5% | Slight overfitting |
| **0.3** | **99.29%** | ✅ Selected - optimal balance |
| 0.4 | 98.8% | Slight underfitting |
| 0.5 | 98.0% | Too much regularization |

**Selected:** 0.3

### Architecture Variations
| Configuration | Val Accuracy | Notes |
|--------------|-------------|-------|
| Dense(64) + Dropout(0.3) | 98.5% | Underfitting |
| **Dense(128) + Dropout(0.3)** | **99.29%** | ✅ Selected |
| Dense(256) + Dropout(0.3) | 99.1% | Overfitting, larger size |
| Dense(128) + Dense(64) + Dropout | 98.8% | Overcomplex |

**Selected:** Single Dense(128) layer

---

## 📈 Model Versioning

### v1.0 - Production Release (Current)
- **Release Date:** 2026-02-13
- **Git Tag:** v1.0-model
- **Model File:** nutriplot_model_v1.h5
- **Accuracy:** 99.00%
- **Status:** ✅ Production
- **Backend Integration:** ✅ Complete

### Future Versions
- v1.1: Planned mobile optimization (TFLite)
- v2.0: Planned expansion to 10+ disease classes
- v3.0: Planned multi-crop support

---

## 🐛 Known Issues & Limitations

### Model Limitations
1. **Training Data Bias:**
   - Trained primarily on laboratory/controlled environment images
   - May underperform on field images with variable lighting/backgrounds
   - Recommend field testing in Phase 16

2. **Class Coverage:**
   - Currently limited to 3 classes (healthy + 2 deficiencies)
   - Does not detect other common diseases (bacterial, fungal, viral)
   - Expansion planned for v2.0

3. **Crop Specificity:**
   - Optimized for tomato/pepper leaf images
   - Performance on other crops not validated
   - Multi-crop support planned for v3.0

### Deployment Considerations
- Inference time (1.1s) acceptable for web app, slow for real-time mobile
- Model size (11MB) acceptable but optimization possible
- No GPU acceleration in current backend deployment

---

## 📝 Experiment Workflow

### Standard Training Procedure
1. **Dataset Preparation**
   - Download from Kaggle/Roboflow
   - Verify image quality and labels
   - Split into train/val/test (70/15/15)
   - Apply data augmentation

2. **Model Configuration**
   - Select base architecture (MobileNetV2)
   - Configure custom head
   - Set hyperparameters
   - Initialize with pre-trained weights

3. **Training**
   - Mount Google Drive (Colab)
   - Load dataset
   - Train for 20 epochs
   - Monitor val_accuracy and val_loss
   - Save best model checkpoint

4. **Evaluation**
   - Generate confusion matrix
   - Calculate per-class metrics
   - Plot training history
   - Test inference speed

5. **Export & Integration**
   - Save model (.h5 format)
   - Export metadata (JSON)
   - Download to local `ml/models/`
   - Test with inference script
   - Integrate with backend API

---

## 🎯 Next Experiments (Phase 17)

### High Priority
- [ ] **Field Image Testing:** Validate on real-world farm photos
- [ ] **TFLite Conversion:** Enable mobile deployment
- [ ] **Model Quantization:** Reduce size and inference time

### Medium Priority
- [ ] **Class Expansion:** Add 5-7 more disease types
- [ ] **Fine-tuning:** Unfreeze last few MobileNetV2 layers
- [ ] **Ensemble Methods:** Test multi-model voting

### Low Priority
- [ ] **Alternative Architectures:** Test EfficientNetB0, ResNet50V2
- [ ] **Advanced Augmentation:** Mixup, CutMix, AutoAugment
- [ ] **Active Learning:** Identify and label edge cases

---

## 📚 References

**Datasets:**
- PlantVillage Dataset (Kaggle)
- Augmented with custom preprocessing

**Papers:**
- MobileNetV2: Inverted Residuals and Linear Bottlenecks (Sandler et al., 2018)
- Transfer Learning for Image Classification (Pan & Yang, 2010)

**Tools:**
- TensorFlow 2.15+
- Keras API
- Google Colab (T4 GPU)
- Matplotlib/Seaborn for visualization

---

**Last Updated:** 2026-02-15  
**Maintained By:** Person 3 (ML Engineer)  
**Status:** ✅ Phase 13 Complete
