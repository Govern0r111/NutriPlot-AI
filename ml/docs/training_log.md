# Training Experiment Log

Track all training experiments, hyperparameters, and results here.

## Experiment Template

```markdown
### Experiment #X - [Date]

**Goal:** [What you're trying to achieve/test]

**Configuration:**
- Base Model: MobileNetV2 / ResNet50 / etc.
- Frozen Layers: [Yes/No, which layers]
- Learning Rate: [value]
- Batch Size: [value]
- Epochs: [value]
- Dropout Rate: [value]
- Optimizer: Adam / SGD / etc.
- Data Augmentation: [list augmentations]
- Dataset Size: [train/val/test counts]
- Class Weights: [Yes/No]

**Results:**
- Final Train Accuracy: [X]%
- Final Val Accuracy: [X]%
- Test Accuracy: [X]%
- Test Loss: [X]
- Training Time: [X minutes]
- Best Epoch: [X]
- Overfitting: [Yes/No, description]

**Per-Class Performance:**
| Class | Precision | Recall | F1 |
|-------|-----------|--------|-----|
| Healthy | X% | X% | X% |
| Nitrogen | X% | X% | X% |
| Potassium | X% | X% | X% |

**Observations:**
- [What worked well]
- [What didn't work]
- [Confusion patterns]
- [Any issues during training]

**Next Steps:**
- [What to try next based on results]
```

---

## Experiments

### Experiment #1 - [Date: YYYY-MM-DD]

**Goal:** Baseline model with standard MobileNetV2 transfer learning

**Configuration:**
- Base Model: MobileNetV2 (ImageNet weights)
- Frozen Layers: All base layers frozen
- Learning Rate: 0.001
- Batch Size: 32
- Epochs: 20
- Dropout Rate: 0.3
- Optimizer: Adam
- Data Augmentation:
  - Rotation: ±15°
  - Brightness: ±20%
  - Horizontal flip
  - Saturation: ±15%
- Dataset Size: 
  - Train: [X] images
  - Val: [X] images
  - Test: [X] images
- Class Weights: No

**Results:**
- Final Train Accuracy: [X]%
- Final Val Accuracy: [X]%
- Test Accuracy: [X]%
- Test Loss: [X]
- Training Time: [X] minutes
- Best Epoch: [X]
- Overfitting: [Yes/No]

**Per-Class Performance:**
| Class | Precision | Recall | F1 |
|-------|-----------|--------|-----|
| Healthy | - | - | - |
| Nitrogen | - | - | - |
| Potassium | - | - | - |

**Confusion Matrix Observations:**
- [Which classes are confused most often]

**Observations:**
- [Fill in after training]

**Next Steps:**
- [Based on results]

---

### Experiment #2 - [Date: YYYY-MM-DD]

[Fill in after first experiment]

---

## Best Model Summary

**Selected Model:** Experiment #[X]  
**Reason:** [Why this model was chosen for production]  
**File:** models/nutriplot_model_v1.h5  
**Test Accuracy:** [X]%  
**Date Deployed:** [Date]

---

## Hyperparameter Search Notes

### Learning Rate
- Tried: 0.0001, 0.001, 0.01
- Best: [X]
- Notes: [Observations]

### Dropout Rate
- Tried: 0.2, 0.3, 0.4, 0.5
- Best: [X]
- Notes: [Observations]

### Architecture Variations
- Dense layer sizes tried: 64, 128, 256
- Best: [X]
- Notes: [Observations]

---

## Data Quality Issues

Track any issues discovered with training data:

1. **[Issue description]**
   - Impact: [How it affected training]
   - Resolution: [What was done]

---

## Future Experiments to Try

- [ ] Unfreeze last few layers of MobileNetV2
- [ ] Try different base models (ResNet, EfficientNet)
- [ ] Implement class weights for imbalanced data
- [ ] Additional augmentation techniques
- [ ] Larger dense layers
- [ ] Different optimizers
- [ ] Learning rate scheduling
- [ ] Mixup/Cutmix augmentation

---

**Template Usage:**
1. Copy the experiment template for each training run
2. Fill in configuration before training
3. Record results immediately after training
4. Add observations and next steps
5. Keep this log updated throughout development
