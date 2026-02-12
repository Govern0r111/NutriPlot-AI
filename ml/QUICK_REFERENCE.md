# Quick Reference Card - NutriPlot AI ML Development

## 🎯 Project Goal
Build an image classifier to detect nutrient deficiencies in plant leaves:
- **Healthy**
- **Nitrogen Deficiency** (yellowing) 
- **Potassium Deficiency** (browning)

---

## 📊 Target Metrics
- ✅ Accuracy: ≥ 85%
- ✅ Inference: < 1 second
- ✅ Confidence threshold: 0.70 (70%)
- ✅ Model size: < 50 MB

---

## 🔄 Workflow Overview

```
1. Get Data (Kaggle) 
   ↓
2. Clean & Label (Roboflow)
   ↓  
3. Train Model (Google Colab)
   ↓
4. Evaluate & Test
   ↓
5. Download Model
   ↓
6. Integrate with Backend
```

---

## 🛠️ Tools & Accounts Needed

| Tool | Purpose | URL | Free? |
|------|---------|-----|-------|
| Google Colab | Model training (GPU) | colab.research.google.com | ✅ Yes |
| Kaggle | Dataset download | kaggle.com | ✅ Yes |
| Roboflow | Data preprocessing | roboflow.com | ✅ Yes |
| Google Drive | Storage | drive.google.com | ✅ Yes |

---

## 📁 ML Folder Structure

```
ml/
├── README.md                  # Overview
├── GETTING_STARTED.md         # Step-by-step guide (START HERE!)
├── requirements.txt           # Python dependencies
│
├── notebooks/
│   └── COLAB_TRAINING_NOTEBOOK.py  # Copy-paste into Colab
│
├── data/
│   ├── raw/                   # Downloaded datasets
│   └── processed/             # After Roboflow
│       ├── train/
│       ├── valid/
│       └── test/
│
├── models/
│   └── nutriplot_model_v1.h5  # Trained model (save here)
│
├── scripts/
│   ├── inference.py           # Test model locally
│   └── evaluate.py            # Generate metrics
│
├── results/
│   ├── plots/                 # Training charts
│   └── metrics/               # Performance metrics
│
└── docs/
    ├── model_card.md          # Model documentation
    └── training_log.md        # Experiment tracking
```

---

## 🚀 Quick Start Commands

### Test Model Locally
```powershell
cd ml
python scripts/inference.py --image test.jpg --model models/nutriplot_model_v1.h5
```

### Evaluate Model
```powershell
python scripts/evaluate.py --model models/nutriplot_model_v1.h5 --data data/processed/test
```

### Copy Model to Backend
```powershell
copy models\nutriplot_model_v1.h5 ..\backend\models\
```

---

## 📋 Phase Checklist

- [ ] **Phase 1:** Colab + Kaggle + Roboflow accounts
- [ ] **Phase 2:** Download dataset (1000+ images)
- [ ] **Phase 3:** Clean & augment in Roboflow  
- [ ] **Phase 4:** Train in Colab (~20 min)
- [ ] **Phase 5:** Download model files
- [ ] **Phase 6:** Test locally
- [ ] **Phase 7:** Copy to backend
- [ ] **Phase 8:** Document results

---

## 🎓 Key Concepts

**Transfer Learning**
- Use pre-trained MobileNetV2 (knows general features)
- Add custom head for our 3 classes
- Much faster than training from scratch!

**Data Augmentation**
- Create variations of existing images
- Helps model generalize better
- Done in Roboflow before training

**Confidence Threshold**
- If prediction confidence < 70%, flag as "inconclusive"
- Better to be unsure than wrong!

---

## 🔧 Model Architecture

```
Input Image (224x224 RGB)
         ↓
MobileNetV2 Base (frozen)
         ↓
GlobalAveragePooling2D
         ↓
Dense(128, relu)
         ↓
Dropout(0.3)
         ↓
Dense(3, softmax)
         ↓
[Healthy, Nitrogen, Potassium]
```

---

## 📊 Interpreting Results

### Confusion Matrix
```
              Predicted
           H    N    K
True  H  [95]  3    2     ← 95 healthy correctly classified
      N   4  [88]  8     ← 88 nitrogen correctly classified  
      K   2   5  [93]    ← 93 potassium correctly classified
```

### Classification Report
- **Precision**: Of predicted X, how many were actually X?
- **Recall**: Of actual X, how many did we catch?
- **F1-Score**: Harmonic mean of precision and recall

---

## ❓ Common Issues & Solutions

### "Low accuracy (<80%)"
- ✅ Add more training data
- ✅ Increase data augmentation
- ✅ Train for more epochs
- ✅ Check data quality

### "Overfitting" (train acc >> val acc)
- ✅ Increase dropout rate
- ✅ Add more augmentation
- ✅ Get more diverse data
- ✅ Use early stopping

### "One class performs badly"
- ✅ Check class balance
- ✅ Review misclassified samples
- ✅ Add more data for that class
- ✅ Verify labels are correct

### "GPU not available in Colab"
- ✅ Runtime → Change runtime type → T4 GPU
- ✅ Restart runtime

---

## 🔗 Important Links

- **Main Guide**: `ml/GETTING_STARTED.md` ← START HERE!
- **Detailed Build List**: `docs/build-list-ml.md`
- **Training Notebook**: `ml/notebooks/COLAB_TRAINING_NOTEBOOK.py`
- **Backend Integration**: `backend/services/ml_engine.py`
- **Project Repo**: https://github.com/Govern0r111/NutriPlot-AI

---

## 💡 Pro Tips

1. **Start with Colab** - Free GPU makes training 10x faster
2. **Quality > Quantity** - 500 good images > 2000 bad images
3. **Test early** - Don't wait to train; test with small dataset first
4. **Document everything** - Fill out training_log.md as you go
5. **Save often** - Download models from Colab immediately
6. **Version control** - Use Git to track model versions

---

## 🎯 Success Definition

Your ML work is complete when:
1. ✅ Model achieves ≥85% test accuracy
2. ✅ All 3 classes perform reasonably well
3. ✅ Model file in `ml/models/` and `backend/models/`
4. ✅ Local inference test works
5. ✅ Backend integration successful
6. ✅ Documentation filled out (model_card.md, training_log.md)

---

**Need Help?** → Start with `GETTING_STARTED.md` for step-by-step instructions!
