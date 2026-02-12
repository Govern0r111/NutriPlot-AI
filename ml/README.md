# NutriPlot AI - Machine Learning Module

This folder contains all ML model training, evaluation, and deployment resources.

## 📁 Folder Structure

```
ml/
├── README.md                          # This file
├── requirements.txt                   # ML-specific Python dependencies
├── notebooks/                         # Training notebooks
│   └── training_notebook.ipynb        # Main training notebook (upload to Colab)
├── models/                            # Trained model files
│   └── .gitkeep                       # (Model files will be added here)
├── data/                              # Dataset management
│   ├── raw/                           # Original downloaded datasets
│   ├── processed/                     # Organized and cleaned data
│   └── README.md                      # Dataset documentation
├── scripts/                           # Python scripts
│   ├── inference.py                   # Standalone inference script
│   ├── preprocess.py                  # Image preprocessing utilities
│   └── evaluate.py                    # Model evaluation script
├── results/                           # Training results
│   ├── plots/                         # Training curves, confusion matrices
│   ├── logs/                          # Training logs
│   └── metrics/                       # Performance metrics
└── docs/                              # ML-specific documentation
    ├── model_card.md                  # Model documentation
    └── training_log.md                # Training experiment log
```

## 🚀 Quick Start Guide

### Phase 1: Environment Setup (Choose One)

#### Option A: Google Colab (Recommended for Training)
1. Go to https://colab.research.google.com
2. Upload `notebooks/training_notebook.ipynb`
3. Runtime → Change runtime type → T4 GPU
4. Follow notebook instructions

#### Option B: Local Setup (For Inference Testing)
```powershell
# From the ml/ directory
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Phase 2: Dataset Acquisition
1. Create accounts:
   - Kaggle: https://kaggle.com
   - Roboflow: https://roboflow.com
2. Search for plant disease datasets
3. Download and organize in `data/raw/`
4. See `data/README.md` for details

### Phase 3: Data Preparation
1. Upload data to Roboflow
2. Configure preprocessing (224x224 resize)
3. Set up augmentation
4. Export with 70/20/10 split
5. Download to `data/processed/`

### Phase 4: Model Training
1. Open notebook in Google Colab
2. Upload processed dataset
3. Run all cells to train
4. Download trained model to `models/`

### Phase 5: Model Evaluation
```python
python scripts/evaluate.py --model models/nutriplot_model_v1.h5
```

### Phase 6: Integration with Backend
1. Copy trained model to: `../backend/models/nutriplot_model_v1.h5`
2. Backend team will handle API integration
3. Test with: `python scripts/inference.py --image test_image.jpg`

## 📊 Current Status

- [ ] Phase 1: Environment Setup
- [ ] Phase 2: Dataset Acquisition
- [ ] Phase 3: Data Preparation (Roboflow)
- [ ] Phase 4: Model Architecture
- [ ] Phase 5: Model Training
- [ ] Phase 6: Model Evaluation
- [ ] Phase 7: Model Export
- [ ] Phase 8: Backend Integration

## 🎯 Success Criteria

- ✅ Model accuracy ≥ 85%
- ✅ Inference time < 1 second
- ✅ Model file size < 50 MB
- ✅ Confidence threshold implemented
- ✅ Integration with backend successful

## 📝 Notes

- Target classes: Healthy, Nitrogen Deficiency, Potassium Deficiency
- Base model: MobileNetV2 (lightweight, efficient)
- Input size: 224x224 RGB
- Confidence threshold: 0.7

## 🔗 Resources

- [Main Build List](../docs/build-list-ml.md)
- [Backend Integration Guide](../backend/README.md)
- [Project Documentation](../docs/)
