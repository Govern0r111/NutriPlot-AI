# Machine Learning Model Development Build List - NutriPlot AI

**Your Name: Person 3 (AI/ML and Computer Vision Engineer)**

**Primary Technologies: Python, TensorFlow, Keras, Google Colab**

---

## 📁 ML Workspace Created

A dedicated `ml/` folder has been created with the following structure:
- **README.md** - Overview and setup guide
- **GETTING_STARTED.md** - Step-by-step tutorial (START HERE!)
- **QUICK_REFERENCE.md** - Quick lookup cheat sheet
- **PROGRESS_TRACKER.md** - Track your progress
- **requirements.txt** - Python dependencies
- **notebooks/** - Training code for Google Colab
- **data/** - For datasets (raw and processed)
- **models/** - For saved model files (.h5)
- **scripts/** - Inference and evaluation scripts
- **results/** - Training plots and metrics
- **docs/** - Model card and training log

**Next Steps:** Follow the detailed instructions in `ml/GETTING_STARTED.md`

---

## Phase 1: Environment and Tools Setup

### 1.1 Google Colab Setup
- [ ] Create Google account if not already available
- [ ] Access Google Colab at colab.research.google.com
- [ ] Create new notebook: "NutriPlot_Model_Training"
- [ ] Change runtime to GPU (T4): Runtime > Change runtime type > T4 GPU
- [ ] Test GPU availability: Run `!nvidia-smi`
- [ ] Mount Google Drive for data persistence

### 1.2 Local Development Environment
- [x] Install Python 3.10+ (Python 3.13.7 installed)
- [x] ML workspace folder created (`ml/` directory)
- [x] Project structure organized with folders for data, models, scripts, results
- [x] Training notebook template created (`ml/notebooks/COLAB_TRAINING_NOTEBOOK.py`)
- [x] Inference and evaluation scripts created
- [x] Documentation files created (README, GETTING_STARTED, QUICK_REFERENCE, PROGRESS_TRACKER)
- [ ] Install dependencies when needed: `pip install -r ml/requirements.txt`

### 1.3 Dataset Management Account
- [ ] Create Kaggle account at kaggle.com
- [ ] Create Roboflow account at roboflow.com
- [ ] Download Kaggle API credentials
- [ ] Familiarize with Kaggle dataset search
- [x] Identified target dataset: PlantVillage (https://www.kaggle.com/datasets/emmarex/plantdisease)

---

## Phase 2: Dataset Acquisition

### 2.1 Search and Download Datasets
- [ ] Search Kaggle for "PlantVillage dataset"
- [ ] Search for "Rice leaf disease dataset"
- [ ] Search for "Corn leaf disease dataset"
- [ ] Download relevant datasets (target: 1000+ images per class)
- [ ] Alternative: Search for "Nutrient deficiency plant dataset"
- [ ] Organize downloaded datasets in Google Drive

### 2.2 Dataset Exploration
- [ ] Count total images downloaded
- [ ] Examine image sizes and formats
- [ ] Identify disease classes that resemble nutrient deficiencies
- [ ] Map disease classes to target classes:
  - Healthy → Healthy
  - Yellowing/Chlorosis images → Nitrogen Deficiency
  - Brown edges/Necrosis images → Potassium Deficiency
- [ ] Document dataset sources and licenses

### 2.3 Initial Dataset Organization
- [ ] Create folder structure:
  ```
  plant_data/
  ├── healthy/
  ├── nitrogen/
  └── potassium/
  ```
- [ ] Manually sort images into appropriate folders
- [ ] Aim for balanced classes (similar number of images per class)
- [ ] Remove corrupted or irrelevant images

---

## Phase 3: Roboflow Data Management

### 3.1 Create Roboflow Project
- [ ] Create new project in Roboflow
- [ ] Select "Classification" as project type
- [ ] Name project: "NutriPlot-Deficiency-Detection"
- [ ] Upload organized images to Roboflow

### 3.2 Data Labeling and Verification
- [ ] Verify all images have correct labels
- [ ] Review and correct any mislabeled images
- [ ] Remove duplicate images
- [ ] Check for data quality issues (blurry, wrong subject)
- [ ] Document data cleaning decisions

### 3.3 Preprocessing Configuration
- [ ] Set resize to 224x224 pixels (MobileNetV2 input size)
- [ ] Configure auto-orient (remove EXIF rotation)
- [ ] Apply auto-contrast enhancement (optional)
- [ ] Preview preprocessing effects

### 3.4 Augmentation Setup
- [ ] Enable rotation: -15° to +15°
- [ ] Enable brightness: -20% to +20%
- [ ] Enable contrast: -15% to +15%
- [ ] Enable saturation: -15% to +15%
- [ ] Enable horizontal flip: Yes
- [ ] Disable vertical flip: No (leaves have natural orientation)
- [ ] Set augmentation multiplier: 3x
- [ ] Generate augmented dataset

### 3.5 Train/Validation/Test Split
- [ ] Configure 70% training, 20% validation, 10% test split
- [ ] Generate dataset version
- [ ] Export dataset in "Folder Structure" format
- [ ] Download exported dataset
- [ ] Verify split distribution is balanced across classes

---

## Phase 4: Training Environment Setup

### 4.1 Google Colab Notebook Setup
- [ ] Import required libraries:
  ```python
  import tensorflow as tf
  from tensorflow import keras
  from tensorflow.keras import layers
  import numpy as np
  import matplotlib.pyplot as plt
  ```
- [ ] Verify TensorFlow version (2.x)
- [ ] Set random seeds for reproducibility
- [ ] Configure GPU memory growth

### 4.2 Upload Dataset to Colab
- [ ] Upload dataset zip to Google Drive
- [ ] Mount Google Drive in Colab
- [ ] Unzip dataset in Colab environment
- [ ] Verify folder structure and image counts

### 4.3 Data Loading Pipeline
- [ ] Create ImageDataGenerator for training data
- [ ] Configure preprocessing: rescaling to 0-1 range
- [ ] Set batch size: 32
- [ ] Set target size: (224, 224)
- [ ] Create validation data generator (no augmentation)
- [ ] Create test data generator (no augmentation)
- [ ] Verify generators produce correct shapes

---

## Phase 5: Model Architecture Implementation

### 5.1 Load Pre-trained Base Model
- [ ] Load MobileNetV2 with ImageNet weights
- [ ] Set include_top=False (remove classification head)
- [ ] Set input_shape=(224, 224, 3)
- [ ] Freeze all base model layers: base_model.trainable = False
- [ ] Print base model summary to verify architecture

### 5.2 Build Classification Head
- [ ] Add GlobalAveragePooling2D layer
- [ ] Add Dense layer: 128 units, ReLU activation
- [ ] Add Dropout layer: 0.3 dropout rate
- [ ] Add output Dense layer: 3 units (classes), softmax activation
- [ ] Create complete model combining base + head
- [ ] Print complete model summary

### 5.3 Model Compilation
- [ ] Set optimizer: Adam with learning_rate=0.001
- [ ] Set loss: categorical_crossentropy
- [ ] Set metrics: ['accuracy']
- [ ] Compile model

---

## Phase 6: Model Training

### 6.1 Training Configuration
- [ ] Set epochs: 20
- [ ] Confirm batch_size: 32
- [ ] Calculate steps_per_epoch from training data size
- [ ] Calculate validation_steps from validation data size

### 6.2 Callbacks Setup
- [ ] Create ModelCheckpoint callback to save best model
- [ ] Create EarlyStopping callback (patience=5, monitor='val_accuracy')
- [ ] Create ReduceLROnPlateau callback (optional)
- [ ] Create TensorBoard callback for visualization (optional)

### 6.3 Execute Training
- [ ] Start training: model.fit()
- [ ] Monitor training and validation accuracy per epoch
- [ ] Monitor training and validation loss per epoch
- [ ] Note epoch with best validation accuracy
- [ ] Save training history for plotting
- [ ] Training target: validation_accuracy > 85%

### 6.4 Training Analysis
- [ ] Plot training vs validation accuracy curves
- [ ] Plot training vs validation loss curves
- [ ] Identify if overfitting occurred (val_loss increasing)
- [ ] Identify if underfitting occurred (both losses high)
- [ ] Document final training and validation metrics

---

## Phase 7: Model Evaluation

### 7.1 Test Set Evaluation
- [ ] Load best model checkpoint
- [ ] Evaluate on test set: model.evaluate()
- [ ] Record test accuracy and loss
- [ ] Compare test accuracy to validation accuracy
- [ ] Document if significant gap exists (indicates overfitting)

### 7.2 Confusion Matrix
- [ ] Generate predictions on test set
- [ ] Convert predictions to class labels
- [ ] Create confusion matrix using sklearn
- [ ] Visualize confusion matrix as heatmap
- [ ] Analyze which classes are confused
- [ ] Calculate per-class accuracy

### 7.3 Classification Report
- [ ] Generate classification report (precision, recall, F1-score)
- [ ] Analyze precision for each class
- [ ] Analyze recall for each class
- [ ] Identify weakest performing class
- [ ] Document performance metrics

### 7.4 Confidence Analysis
- [ ] Examine confidence score distribution for correct predictions
- [ ] Examine confidence score distribution for incorrect predictions
- [ ] Identify threshold for "low confidence" (recommend 0.7)
- [ ] Count predictions below confidence threshold

---

## Phase 8: Model Improvement (If Needed)

### 8.1 If Accuracy < 85%
- [ ] Collect more training data
- [ ] Increase augmentation diversity
- [ ] Try unfreezing last few layers of base model
- [ ] Adjust learning rate (try 0.0001)
- [ ] Increase epochs (try 30)
- [ ] Adjust dropout rate (try 0.4 or 0.5)
- [ ] Retrain and re-evaluate

### 8.2 If Overfitting Detected
- [ ] Increase dropout rate
- [ ] Add more augmentation
- [ ] Reduce model complexity (smaller Dense layer)
- [ ] Add L2 regularization
- [ ] Collect more training data
- [ ] Apply early stopping more aggressively

### 8.3 If Class Imbalance Detected
- [ ] Calculate class weights
- [ ] Apply class weights during training
- [ ] Collect more data for underrepresented class
- [ ] Apply targeted augmentation to minority class

---

## Phase 9: Model Export

### 9.1 Save Model in Keras Format
- [ ] Save complete model: model.save('nutriplot_model_v1.h5')
- [ ] Verify file size (should be ~15-20 MB)
- [ ] Test loading saved model
- [ ] Verify loaded model predictions match original

### 9.2 Model Metadata Documentation
- [ ] Document model version: v1.0
- [ ] Document training date
- [ ] Document dataset size and composition
- [ ] Document final accuracy metrics
- [ ] Document confidence threshold recommendation
- [ ] Create model_info.json with all metadata

### 9.3 Download Model Files
- [ ] Download .h5 file from Colab to local machine
- [ ] Download training history plots
- [ ] Download confusion matrix
- [ ] Download model_info.json
- [ ] Store in project repository under ml-model/

---

## Phase 10: TensorFlow Lite Conversion (Optional Optimization)

### 10.1 Convert to TFLite
- [ ] Create TFLite converter
- [ ] Convert model: converter.convert()
- [ ] Save as nutriplot_model_v1.tflite
- [ ] Compare file sizes (TFLite should be ~4x smaller)

### 10.2 Test TFLite Model
- [ ] Load TFLite model with interpreter
- [ ] Run inference on sample images
- [ ] Compare predictions to Keras model
- [ ] Measure inference time improvement

### 10.3 Quantization (Further Optimization)
- [ ] Apply post-training quantization
- [ ] Test quantized model accuracy
- [ ] Ensure accuracy degradation < 2%
- [ ] Save quantized model

---

## Phase 11: Inference Pipeline Implementation

### 11.1 Image Preprocessing Function
- [ ] Create preprocess_image() function
- [ ] Accept image file path or bytes
- [ ] Resize to (224, 224)
- [ ] Convert to array and expand dimensions
- [ ] Apply MobileNetV2 preprocessing
- [ ] Return preprocessed tensor
- [ ] Test with sample images

### 11.2 Prediction Function
- [ ] Create predict_deficiency() function
- [ ] Load model (once at startup)
- [ ] Accept preprocessed image tensor
- [ ] Run model.predict()
- [ ] Extract class probabilities
- [ ] Get argmax for predicted class
- [ ] Map index to class name: {0: 'healthy', 1: 'nitrogen', 2: 'potassium'}
- [ ] Return class label and confidence score
- [ ] Test with variety of images

### 11.3 Confidence Threshold Logic
- [ ] Implement check: if max_confidence < 0.7
- [ ] Return "inconclusive" for low confidence
- [ ] Log low confidence cases
- [ ] Test threshold with edge cases

---

## Phase 12: Backend Integration

### 12.1 Create ml_engine.py Module
- [ ] Write complete Python module for inference
- [ ] Include model loading on module import
- [ ] Include preprocess_image() function
- [ ] Include predict_deficiency() function
- [ ] Add error handling for file loading errors
- [ ] Add error handling for inference errors
- [ ] Add logging for predictions

### 12.2 Integration Testing
- [ ] Test module imports correctly
- [ ] Test model loads successfully
- [ ] Test prediction on sample images
- [ ] Measure inference time (target: <1 second)
- [ ] Test with various image formats (JPEG, PNG)
- [ ] Test error handling with invalid inputs

### 12.3 Coordinate with Backend Team
- [ ] Share ml_engine.py with Person 1 (Backend)
- [ ] Document function signatures and expected inputs/outputs
- [ ] Provide example usage code
- [ ] Help integrate into FastAPI endpoint
- [ ] Troubleshoot integration issues
- [ ] Verify predictions work through API

---

## Phase 13: Model Versioning and Tracking

### 13.1 Version Control
- [ ] Commit model file to Git repository
- [ ] Use Git LFS if model file > 100MB
- [ ] Tag model version: git tag v1.0-model
- [ ] Document model in version control

### 13.2 Experiment Tracking
- [ ] Document all training experiments
- [ ] Record hyperparameters for each experiment
- [ ] Record results for each experiment
- [ ] Identify best performing configuration
- [ ] Create experiment log file

---

## Phase 14: Documentation

### 14.1 Technical Documentation
- [ ] Write ml-model/README.md
- [ ] Document dataset sources and preparation
- [ ] Document model architecture
- [ ] Document training procedure
- [ ] Document evaluation results
- [ ] Document inference usage

### 14.2 Model Card
- [ ] Create model_card.md
- [ ] Describe intended use case
- [ ] Document limitations and failure modes
- [ ] List training data characteristics
- [ ] Document performance metrics
- [ ] Include ethical considerations
- [ ] Describe recommended operating conditions

### 14.3 Code Documentation
- [ ] Add docstrings to all functions
- [ ] Comment complex preprocessing logic
- [ ] Document expected input/output formats
- [ ] Provide usage examples

---

## Phase 15: Performance Benchmarking

### 15.1 Inference Speed Testing
- [ ] Measure single image inference time
- [ ] Measure batch inference time (8 images)
- [ ] Test on CPU vs GPU
- [ ] Document performance metrics
- [ ] Identify if optimization needed

### 15.2 Memory Usage Testing
- [ ] Measure model loading memory footprint
- [ ] Measure inference memory usage
- [ ] Test with multiple concurrent inferences
- [ ] Document memory requirements

---

## Phase 16: Production Readiness

### 16.1 Error Handling
- [ ] Handle corrupted image files
- [ ] Handle incorrect image dimensions
- [ ] Handle out-of-memory errors
- [ ] Return meaningful error messages
- [ ] Log all errors for debugging

### 16.2 Monitoring Setup
- [ ] Add logging for every prediction
- [ ] Log inference time for each prediction
- [ ] Log confidence scores
- [ ] Log model version used
- [ ] Create monitoring dashboard plan

### 16.3 Model Deployment Checklist
- [ ] Verify model file integrity (checksum)
- [ ] Test model in production-like environment
- [ ] Verify inference speed meets requirements
- [ ] Verify accuracy on production data samples
- [ ] Create rollback plan if model underperforms

---

## Phase 17: Continuous Improvement Planning

### 17.1 Data Collection Strategy
- [ ] Plan for collecting production predictions
- [ ] Plan for collecting user feedback (correct/incorrect)
- [ ] Design data annotation workflow for new data
- [ ] Set up data storage for retraining

### 17.2 Retraining Pipeline
- [ ] Document retraining procedure
- [ ] Define retraining triggers (monthly, data volume, performance drop)
- [ ] Plan for A/B testing new models
- [ ] Create model comparison framework

### 17.3 Active Learning
- [ ] Identify low-confidence predictions for review
- [ ] Prioritize edge cases for additional training data
- [ ] Plan iterative model improvement cycles

---

## Phase 18: Advanced Features (Optional)

### 18.1 Multi-Deficiency Detection
- [ ] Research multi-label classification approach
- [ ] Design model to detect multiple deficiencies simultaneously
- [ ] Requires new dataset with multi-label annotations
- [ ] Plan for future implementation

### 18.2 Severity Classification
- [ ] Add regression head to predict deficiency severity
- [ ] Requires dataset with severity annotations
- [ ] Plan for future implementation

### 18.3 Explainable AI
- [ ] Implement Grad-CAM visualization
- [ ] Show which parts of leaf drove classification
- [ ] Help users understand model decisions

---

## Phase 19: Testing and Validation

### 19.1 Unit Tests
- [ ] Write tests for preprocessing function
- [ ] Write tests for prediction function
- [ ] Write tests for error handling
- [ ] Achieve 80%+ code coverage

### 19.2 Integration Tests
- [ ] Test complete inference pipeline
- [ ] Test with various image formats
- [ ] Test with edge cases (very small/large images)
- [ ] Test concurrent inference requests

### 19.3 Real-World Testing
- [ ] Test with images from actual farmers (if available)
- [ ] Compare model predictions to agronomist assessments
- [ ] Collect feedback on accuracy
- [ ] Identify failure patterns

---

## Phase 20: Knowledge Transfer

### 20.1 Team Training
- [ ] Present model to team
- [ ] Explain architecture and decisions
- [ ] Demonstrate inference pipeline
- [ ] Answer technical questions
- [ ] Provide troubleshooting guide

### 20.2 Handover to Backend
- [ ] Ensure Backend Engineer can run inference
- [ ] Verify integration works end-to-end
- [ ] Provide debugging support
- [ ] Document common issues and solutions

---

## Ongoing Maintenance Tasks

### Regular Updates
- [ ] Monitor model performance metrics monthly
- [ ] Review misclassified examples
- [ ] Collect additional training data
- [ ] Retrain model quarterly or when performance drops

### Monitoring
- [ ] Track prediction distribution (class balance)
- [ ] Monitor average confidence scores
- [ ] Track inference latency trends
- [ ] Monitor error rates

---

## Success Criteria

Your ML model is complete when:
- ✅ Model achieves 85%+ validation accuracy
- ✅ Confusion matrix shows no severe class confusion
- ✅ Model exported successfully (.h5 format)
- ✅ Inference pipeline tested and working
- ✅ Integration with backend successful
- ✅ Inference time < 1 second per image
- ✅ Low confidence threshold implemented
- ✅ Documentation complete and clear
- ✅ Model card created
- ✅ Backend team can use model independently

**Total Estimated Time: 4-5 weeks for one developer**
