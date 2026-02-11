# Model Card: NutriPlot AI Nutrient Deficiency Detector

## Model Details

**Model Name:** NutriPlot Nutrient Deficiency Detector  
**Version:** v1.0  
**Date:** [To be filled after training]  
**Model Type:** Image Classification (CNN)  
**Framework:** TensorFlow/Keras  
**Architecture:** MobileNetV2 (Transfer Learning)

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
- [To be filled: List actual datasets used]
- Example: PlantVillage dataset, Kaggle datasets

**Dataset Size:**
- Training: [X] images
- Validation: [X] images
- Test: [X] images
- Total: [X] images

**Class Distribution:**
- Healthy: [X]%
- Nitrogen Deficiency: [X]%
- Potassium Deficiency: [X]%

**Data Augmentation:**
- Rotation: ±15°
- Brightness: ±20%
- Contrast: ±15%
- Saturation: ±15%
- Horizontal flip

## Performance Metrics

**Test Set Performance:**
- Accuracy: [X]%
- Loss: [X]

**Per-Class Performance:**

| Class | Precision | Recall | F1-Score |
|-------|-----------|--------|----------|
| Healthy | [X]% | [X]% | [X]% |
| Nitrogen Deficiency | [X]% | [X]% | [X]% |
| Potassium Deficiency | [X]% | [X]% | [X]% |

**Inference Speed:**
- Average: [X] ms per image
- Hardware: [CPU/GPU type]

## Limitations

### Known Limitations
1. **Limited deficiency types:** Only detects 2 deficiency types (N and K)
2. **Single deficiency:** Cannot detect multiple simultaneous deficiencies
3. **Visual similarity:** May confuse symptoms that look similar visually
4. **Image quality:** Performance degrades with poor lighting, blur, or obstructions
5. **Crop variety:** Trained primarily on [specific crops], may not generalize to all crops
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
- Size: ~[X] MB
- Optional: TensorFlow Lite version available

**Dependencies:**
- TensorFlow 2.x
- Python 3.8+
- Pillow for image processing

**Hardware Requirements:**
- Minimum: CPU (Intel i5 or equivalent)
- Recommended: GPU for faster inference
- Memory: 2GB RAM minimum

## Version History

### v1.0 - [Date]
- Initial release
- 3-class classifier (Healthy, N, K deficiencies)
- MobileNetV2 architecture
- Baseline performance: [X]% accuracy

### Future Versions
- v1.1: Add Phosphorus deficiency detection
- v2.0: Multi-label classification (multiple deficiencies)
- v2.1: Severity scoring

## Contact

**Model Developer:** [Your Name/Team]  
**Project:** NutriPlot AI  
**Repository:** https://github.com/Govern0r111/NutriPlot-AI  
**Issues:** Submit via GitHub Issues

## License

[To be determined - specify model license]

## References

1. [Dataset citations]
2. MobileNetV2: Sandler et al., 2018
3. [Other relevant papers or resources]

---

**Last Updated:** [Date]
