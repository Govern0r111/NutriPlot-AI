# Active Learning Strategy - Phase 17.3

**Purpose:** Intelligently select the most valuable images for annotation to maximize model improvement with minimal labeling effort.

**Date:** February 15, 2026  
**Model Version:** v1 (99% test accuracy)

---

## 1. Active Learning Overview

### 1.1 What is Active Learning?

**Traditional Approach:**
- Randomly select images for annotation
- Equal effort on easy and hard cases
- Inefficient use of annotation budget

**Active Learning Approach:**
- Intelligently prioritize uncertain/informative cases
- Focus annotation effort where it matters most
- 2-10x more efficient than random sampling

### 1.2 Goals

- **Maximize Learning:** Select images that will most improve model
- **Minimize Cost:** Reduce number of annotations needed
- **Target Weaknesses:** Focus on model's failure modes
- **Balance Dataset:** Address class imbalance and edge cases

### 1.3 Expected Impact

**With Active Learning:**
- 500 strategically selected images ≈ 2,000 random images
- Faster improvement on edge cases
- More efficient use of annotation budget
- Targeted improvement in weak areas

---

## 2. Uncertainty Sampling Strategies

### 2.1 Strategy 1: Low Confidence Predictions

**Method:** Select predictions where model is least confident

**Implementation:**
```python
def select_low_confidence(predictions, threshold=0.7, top_n=100):
    """
    Select images where max probability < threshold
    
    Args:
        predictions: List of (prediction_id, probabilities)
        threshold: Confidence threshold (default: 0.7)
        top_n: Number of images to select
    
    Returns:
        List of prediction_ids to annotate
    """
    uncertain_predictions = []
    
    for pred_id, probs in predictions:
        max_confidence = max(probs)
        
        if max_confidence < threshold:
            uncertaint_predictions.append({
                'prediction_id': pred_id,
                'max_confidence': max_confidence,
                'uncertainty_score': 1 - max_confidence
            })
    
    # Sort by uncertainty (highest first)
    uncertain_predictions.sort(key=lambda x: x['uncertainty_score'], reverse=True)
    
    # Return top N most uncertain
    return [p['prediction_id'] for p in uncertain_predictions[:top_n]]
```

**When to Use:**
- General improvement across all classes
- Initial active learning iterations
- Most straightforward approach

**Example:**
```
Confident:   [0.95, 0.03, 0.02, ...] → Skip (model is sure)
Uncertain:   [0.42, 0.38, 0.20, ...] → Annotate (model confused)
```

### 2.2 Strategy 2: Margin Sampling

**Method:** Select images where top 2 predictions are close

**Implementation:**
```python
def select_small_margin(predictions, top_n=100):
    """
    Select images where difference between top-2 predictions is small
    
    Args:
        predictions: List of (prediction_id, probabilities)
        top_n: Number of images to select
    
    Returns:
        List of prediction_ids to annotate
    """
    margin_predictions = []
    
    for pred_id, probs in predictions:
        sorted_probs = sorted(probs, reverse=True)
        top1 = sorted_probs[0]
        top2 = sorted_probs[1]
        
        margin = top1 - top2  # Difference between top 2
        
        margin_predictions.append({
            'prediction_id': pred_id,
            'margin': margin,
            'top_classes': get_top_classes(probs, n=2)
        })
    
    # Sort by margin (smallest first = most uncertain)
    margin_predictions.sort(key=lambda x: x['margin'])
    
    return [p['prediction_id'] for p in margin_predictions[:top_n]]
```

**When to Use:**
- Distinguish between confusable classes (e.g., Nitrogen vs Potassium)
- Fine-grained improvements
- After initial uncertainty sampling

**Example:**
```
Large margin:  [0.92, 0.05, ...] → Skip (clear winner)
Small margin:  [0.48, 0.45, ...] → Annotate (nearly tied)
```

### 2.3 Strategy 3: Entropy-Based Selection

**Method:** Select images with highest prediction entropy (disorder)

**Implementation:**
```python
import numpy as np

def calculate_entropy(probabilities):
    """
    Calculate Shannon entropy of probability distribution
    
    Higher entropy = more uncertain
    """
    # Avoid log(0)
    probs = np.array(probabilities) + 1e-10
    entropy = -np.sum(probs * np.log2(probs))
    return entropy

def select_high_entropy(predictions, top_n=100):
    """
    Select images with highest prediction entropy
    """
    entropy_predictions = []
    
    for pred_id, probs in predictions:
        entropy = calculate_entropy(probs)
        
        entropy_predictions.append({
            'prediction_id': pred_id,
            'entropy': entropy
        })
    
    # Sort by entropy (highest first)
    entropy_predictions.sort(key=lambda x: x['entropy'], reverse=True)
    
    return [p['prediction_id'] for p in entropy_predictions[:top_n]]
```

**When to Use:**
- Multi-label classification (future Phase 18)
- When uncertainty spread across many classes
- Most theoretically sound approach

**Example:**
```
Low entropy:   [0.98, 0.01, 0.01, ...] → Skip
High entropy:  [0.25, 0.25, 0.20, ...] → Annotate
```

---

## 3. Diversity Sampling

### 3.1 Strategy 4: Cluster-Based Diversity

**Method:** Select diverse images that cover different visual patterns

**Implementation:**
```python
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import euclidean_distances

def select_diverse_samples(image_embeddings, predictions, top_n=100):
    """
    Select diverse samples using clustering
    
    Args:
        image_embeddings: Feature vectors from model (before final layer)
        predictions: Corresponding predictions
        top_n: Number of images to select
    
    Returns:
        Diverse set of prediction_ids
    """
    # Cluster embeddings into N groups
    kmeans = KMeans(n_clusters=top_n, random_state=42)
    clusters = kmeans.fit_predict(image_embeddings)
    
    # Select one image per cluster (closest to centroid)
    selected = []
    for i in range(top_n):
        cluster_mask = clusters == i
        cluster_embeddings = image_embeddings[cluster_mask]
        cluster_pred_ids = predictions[cluster_mask]
        
        # Find closest to centroid
        centroid = kmeans.cluster_centers_[i]
        distances = euclidean_distances([centroid], cluster_embeddings)[0]
        closest_idx = np.argmin(distances)
        
        selected.append(cluster_pred_ids[closest_idx])
    
    return selected
```

**When to Use:**
- Ensure coverage of different image types
- Prevent selection of many similar images
- Complement uncertainty sampling

**Benefit:** Avoid annotating 100 similar low-light images when 10 would suffice

### 3.2 Strategy 5: Per-Class Sampling

**Method:** Sample uncertain images from each class separately

**Implementation:**
```python
def select_balanced_uncertain(predictions, images_per_class=10):
    """
    Select uncertain samples from each predicted class
    
    Ensures all classes get attention, not just frequently predicted ones
    """
    # Group by predicted class
    class_groups = {}
    for pred_id, probs in predictions:
        predicted_class = get_predicted_class(probs)
        confidence = max(probs)
        
        if predicted_class not in class_groups:
            class_groups[predicted_class] = []
        
        class_groups[predicted_class].append({
            'prediction_id': pred_id,
            'confidence': confidence
        })
    
    # Select N least confident from each class
    selected = []
    for class_name, preds in class_groups.items():
        # Sort by confidence (lowest first)
        preds.sort(key=lambda x: x['confidence'])
        
        # Take top N
        class_selected = [p['prediction_id'] for p in preds[:images_per_class]]
        selected.extend(class_selected)
    
    return selected
```

**When to Use:**
- Address class imbalance
- Ensure minority classes get attention
- Targeted improvement for specific deficiency types

---

## 4. User Feedback Integration

### 4.1 Strategy 6: Prioritize User Corrections

**Method:** When users correct predictions, prioritize similar images

**Implementation:**
```python
def select_from_user_feedback(user_corrections, all_predictions, top_n=100):
    """
    Find similar images to ones users corrected
    
    Args:
        user_corrections: List of (pred_id, wrong_class, correct_class)
        all_predictions: All production predictions
        top_n: Number to select
    """
    # Get embeddings of corrected images
    corrected_embeddings = get_embeddings(user_corrections)
    all_embeddings = get_embeddings(all_predictions)
    
    # Find nearest neighbors to corrected images
    from sklearn.neighbors import NearestNeighbors
    
    nn = NearestNeighbors(n_neighbors=10)
    nn.fit(all_embeddings)
    
    selected_indices = set()
    
    for corrected_emb in corrected_embeddings:
        # Find 10 most similar images
        distances, indices = nn.kneighbors([corrected_emb])
        selected_indices.update(indices[0])
    
    # Convert to prediction IDs
    selected = [all_predictions[i]['prediction_id'] for i in selected_indices]
    
    return selected[:top_n]
```

**Rationale:**
- If model got one image wrong, likely getting similar images wrong
- Targeted fix for specific failure modes
- Directly responds to user pain points

**Example:**
```
User corrects: Image A (predicted N, actually P)
System finds: Similar images B, C, D (also may be mispredicted)
Action: Annotate B, C, D to fix this pattern
```

### 4.2 Strategy 7: Disagreement Sampling

**Method:** Find images where different model versions disagree

**Implementation:**
```python
def select_model_disagreements(predictions_v1, predictions_v2, top_n=100):
    """
    Select images where v1 and v2 models disagree
    
    Useful during retraining to understand model changes
    """
    disagreements = []
    
    for pred_id in predictions_v1.keys():
        v1_class = predictions_v1[pred_id]['predicted_class']
        v2_class = predictions_v2[pred_id]['predicted_class']
        
        if v1_class != v2_class:
            # Models disagree - interesting case!
            disagreements.append({
                'prediction_id': pred_id,
                'v1_class': v1_class,
                'v2_class': v2_class,
                'v1_confidence': predictions_v1[pred_id]['confidence'],
                'v2_confidence': predictions_v2[pred_id]['confidence']
            })
    
    # Prioritize high-confidence disagreements (both models sure, but different)
    disagreements.sort(
        key=lambda x: min(x['v1_confidence'], x['v2_confidence']),
        reverse=True
    )
    
    return [d['prediction_id'] for d in disagreements[:top_n]]
```

**When to Use:**
- During A/B testing of model versions
- Understanding what changed in retraining
- Identifying edge cases

---

## 5. Combined Strategy (Recommended)

### 5.1 Multi-Strategy Selection

**Approach:** Combine multiple strategies for best results

**Weekly Annotation Budget: 200 images**

**Distribution:**
```
50 images  (25%) - Low confidence (Strategy 1)
30 images  (15%) - Small margin (Strategy 2)
40 images  (20%) - User corrections + similar (Strategy 6)
30 images  (15%) - Per-class balanced (Strategy 5)
30 images  (15%) - Diverse samples (Strategy 4)
20 images  (10%) - High entropy (Strategy 3)
```

### 5.2 Implementation

**Script:** `ml/scripts/select_for_annotation.py`

```python
# ml/scripts/select_for_annotation.py

from strategies import (
    select_low_confidence,
    select_small_margin,
    select_high_entropy,
    select_diverse_samples,
    select_balanced_uncertain,
    select_from_user_feedback
)

def select_annotation_batch(
    production_predictions,
    user_corrections,
    embeddings,
    batch_size=200
):
    """
    Select most valuable images for annotation using multiple strategies
    
    Returns:
        List of prediction_ids to send for annotation
    """
    selected = []
    
    # Strategy 1: Low confidence (50 images)
    low_conf = select_low_confidence(production_predictions, top_n=50)
    selected.extend(low_conf)
    
    # Strategy 2: Small margin (30 images)
    small_margin = select_small_margin(production_predictions, top_n=30)
    selected.extend(small_margin)
    
    # Strategy 6: User feedback (40 images)
    if user_corrections:
        feedback_based = select_from_user_feedback(
            user_corrections, production_predictions, top_n=40
        )
        selected.extend(feedback_based)
    
    # Strategy 5: Per-class (30 images)
    per_class = select_balanced_uncertain(production_predictions, images_per_class=3)
    selected.extend(per_class[:30])
    
    # Strategy 4: Diversity (30 images)
    diverse = select_diverse_samples(embeddings, production_predictions, top_n=30)
    selected.extend(diverse)
    
    # Strategy 3: High entropy (20 images)
    high_ent = select_high_entropy(production_predictions, top_n=20)
    selected.extend(high_ent)
    
    # Remove duplicates (some may appear in multiple strategies)
    selected = list(set(selected))
    
    # If over budget, prioritize by strategy order
    if len(selected) > batch_size:
        selected = selected[:batch_size]
    
    print(f"✅ Selected {len(selected)} images for annotation")
    return selected
```

**Usage:**
```bash
# Run weekly to generate annotation batch
python ml/scripts/select_for_annotation.py \
    --week 2026-02-15 \
    --output data/annotation_batch_20260215.json
```

---

## 6. Active Learning Loop

### 6.1 Iteration Process

**Weekly Cycle:**

```
Week 1:
├── Monday: Select 200 images using active learning
├── Tuesday-Thursday: Annotators label images
├── Friday: Quality check annotations
└── Weekend: Images added to training pool

Week 2-4: Repeat

Month End:
├── Evaluate: Did we collect 800+ quality annotations?
├── Decide: Trigger retraining or continue collecting?
└── Retrain if threshold met
```

### 6.2 Metrics to Track

**Per Iteration:**
- Number of images selected
- Strategy distribution
- Annotation quality (inter-annotator agreement)
- Time to annotate (efficiency)

**Cumulative:**
- Total images annotated
- Class distribution improvement
- Model improvement (if retrained)
- Cost per image

### 6.3 Stopping Criteria

**When to Stop Active Learning:**
- Model accuracy >99.5% on production data
- No low-confidence predictions (<70%) for 2+ weeks
- User correction rate <2%
- Annotation budget exhausted
- Diminishing returns (new data not improving model)

---

## 7. Implementation Details

### 7.1 Database Queries

**Get Uncertain Predictions:**
```sql
-- Get low confidence predictions from last week
SELECT 
    prediction_id,
    predicted_class,
    confidence_score,
    all_class_probabilities,
    image_hash
FROM production_predictions
WHERE 
    timestamp >= NOW() - INTERVAL '7 days'
    AND confidence_score < 0.7
    AND prediction_id NOT IN (
        -- Exclude already annotated
        SELECT prediction_id FROM annotated_images
    )
ORDER BY confidence_score ASC
LIMIT 100;
```

**Get User Corrections:**
```sql
-- Get predictions that users corrected
SELECT 
    pp.prediction_id,
    pp.predicted_class as wrong_class,
    pf.correct_class,
    pp.image_hash
FROM production_predictions pp
JOIN prediction_feedback pf ON pp.prediction_id = pf.prediction_id
WHERE 
    pf.is_correct = FALSE
    AND pf.timestamp >= NOW() - INTERVAL '7 days'
ORDER BY pf.timestamp DESC;
```

### 7.2 Feature Extraction for Diversity

**Extract embeddings from model:**
```python
# ml/scripts/extract_embeddings.py

from tensorflow import keras
import numpy as np

def extract_embeddings(model_path, images):
    """
    Extract feature vectors (embeddings) from model
    
    Use output from second-to-last layer (before softmax)
    """
    # Load model
    model = keras.models.load_model(model_path)
    
    # Create embedding model (remove final classification layer)
    embedding_model = keras.Model(
        inputs=model.input,
        outputs=model.layers[-2].output  # Second-to-last layer
    )
    
    # Extract embeddings
    embeddings = []
    for img in images:
        preprocessed = preprocess_image(img)
        embedding = embedding_model.predict(preprocessed)
        embeddings.append(embedding)
    
    return np.array(embeddings)
```

**Usage:**
```python
# Get embeddings for all production images
embeddings = extract_embeddings(
    model_path='ml/models/nutriplot_model_v1.h5',
    images=production_images
)

# Use for diversity sampling
diverse_samples = select_diverse_samples(embeddings, predictions, top_n=30)
```

### 7.3 Annotation Interface Integration

**Export selected images for annotation:**
```python
# ml/scripts/export_for_annotation.py

import json
import shutil
from pathlib import Path

def export_annotation_batch(selected_prediction_ids, output_dir):
    """
    Export selected images to annotation tool
    
    Creates folder structure and manifest for Label Studio
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    manifest = []
    
    for i, pred_id in enumerate(selected_prediction_ids):
        # Get image from storage
        image_data = get_image_by_prediction_id(pred_id)
        
        # Save image
        image_path = output_dir / f"image_{i:04d}.jpg"
        save_image(image_data, image_path)
        
        # Add to manifest
        manifest.append({
            'image': str(image_path),
            'prediction_id': pred_id,
            'predicted_class': image_data['predicted_class'],
            'confidence': image_data['confidence'],
            'selection_strategy': image_data['strategy']
        })
    
    # Save manifest
    with open(output_dir / 'manifest.json', 'w') as f:
        json.dump(manifest, f, indent=2)
    
    print(f"✅ Exported {len(manifest)} images to {output_dir}")
    
    # Create Label Studio import file
    create_labelstudio_import(manifest, output_dir / 'labelstudio_import.json')
```

---

## 8. Performance Evaluation

### 8.1 Compare Active vs Random Sampling

**Experiment:** Compare model trained with active learning vs random sampling

**Setup:**
```
Experiment A (Active Learning):
- Week 1-4: Select 800 images using strategies
- Annotate and retrain
- Measure: Model accuracy on test set

Experiment B (Random Sampling):
- Week 1-4: Select 800 random images
- Annotate and retrain
- Measure: Model accuracy on test set

Comparison:
- Did active learning achieve higher accuracy?
- How much higher? (target: +2-5%)
- Was annotation efficiency better?
```

**Expected Results:**
```
Random Sampling:   99.0% → 99.3% accuracy (+0.3%)
Active Learning:   99.0% → 99.8% accuracy (+0.8%)

Improvement: 2.6x more effective
```

### 8.2 Metrics for Active Learning Success

**Key Metrics:**

| Metric | Target | Actual |
|--------|--------|--------|
| Annotation efficiency | 2-3x vs random | TBD |
| Images to +1% accuracy | <2000 | TBD |
| Edge case coverage | >90% | TBD |
| Cost savings | 50% | TBD |
| Time to retraining threshold | 4-6 weeks | TBD |

### 8.3 Continuous Improvement

**Track Over Time:**
- Which strategies perform best?
- Is diversity sampling necessary?
- Optimal batch size? (200 vs 100 vs 500)
- Optimal selection frequency? (weekly vs biweekly)

**Adjust Strategy:**
- If Strategy 1 (low confidence) always best → allocate more budget
- If Strategy 4 (diversity) not helping → reduce or remove
- If user feedback rare → deprioritize Strategy 6

---

## 9. Edge Case Handling

### 9.1 Rare Deficiency Types

**Problem:** Some deficiencies rarely occur in production

**Solution:**
```python
def boost_rare_classes(predictions, min_samples_per_class=20):
    """
    Ensure minimum representation of rare classes
    """
    # Count predictions per class (from last month)
    class_counts = get_class_distribution(predictions)
    
    # Find rare classes
    rare_classes = [
        cls for cls, count in class_counts.items()
        if count < min_samples_per_class
    ]
    
    # For each rare class, select available uncertain examples
    boosted_selection = []
    for rare_class in rare_classes:
        # Get predictions for this class
        class_predictions = [
            p for p in predictions
            if p['predicted_class'] == rare_class
        ]
        
        # Sort by uncertainty
        class_predictions.sort(key=lambda x: x['confidence'])
        
        # Select however many we have (up to needed amount)
        needed = min_samples_per_class - class_counts[rare_class]
        selected = class_predictions[:needed]
        boosted_selection.extend(selected)
    
    return boosted_selection
```

### 9.2 Seasonal Patterns

**Problem:** Some deficiencies seasonal (e.g., iron in spring)

**Solution:**
- Track temporal patterns
- Anticipate seasonal shifts
- Collect diverse seasonal data proactively

```python
def seasonal_sampling(predictions, current_month):
    """
    Prioritize deficiencies relevant to current season
    """
    seasonal_priorities = {
        'spring': ['Iron Deficiency', 'Nitrogen Deficiency'],
        'summer': ['Potassium Deficiency', 'Magnesium Deficiency'],
        'fall': ['Phosphorus Deficiency'],
        'winter': ['Nitrogen Deficiency']
    }
    
    season = get_season(current_month)
    priority_classes = seasonal_priorities[season]
    
    # Boost selection from priority classes
    # ... implementation ...
```

### 9.3 Ambiguous Images

**Problem:** Some images genuinely ambiguous (even for experts)

**Solution:**
- Multiple annotators (3+)
- If no consensus → mark as "uncertain"
- Don't include in training (can hurt model)
- Track % ambiguous (should be <5%)

---

## 10. Automation and Tooling

### 10.1 Automated Selection Pipeline

**Cron Job:** Run weekly selection automatically

```bash
# crontab
# Every Monday at 9am
0 9 * * 1 /usr/bin/python /path/to/select_for_annotation.py --auto
```

**Script:** `ml/scripts/select_for_annotation.py --auto`
- Fetches last week's production predictions
- Runs all selection strategies
- Generates annotation batch
- Sends to annotation team
- Logs metrics

### 10.2 Monitoring Dashboard

**Streamlit Dashboard:** `ml/dashboards/active_learning_dashboard.py`

**Features:**
- Uncertainty distribution plot
- Selected images preview
- Strategy breakdown pie chart
- Cumulative annotation progress
- Model improvement over time

**View:**
```bash
streamlit run ml/dashboards/active_learning_dashboard.py
```

### 10.3 Notification System

**Alert Annotators:**
```python
# When batch ready
send_slack_message(
    channel='#nutriplot-annotation',
    message=f'''
    🎯 New annotation batch ready!
    
    - Week: 2026-02-15
    - Images: 200
    - Platform: Label Studio
    - Deadline: Friday 5pm
    
    Link: https://labelstudio.nutriplot.ai/batch_20260215
    '''
)
```

---

## 11. Success Criteria

**After 3 Months of Active Learning:**
- ✅ 2,000+ strategically selected images annotated
- ✅ Model improvement 2x faster than random sampling
- ✅ Edge case accuracy improved by 5%+
- ✅ Annotation efficiency >2x vs random
- ✅ User correction rate decreased by 30%+
- ✅ All classes have sufficient representation

**After 6 Months:**
- ✅ Self-sustaining pipeline (minimal manual intervention)
- ✅ Clear data-driven strategy selection
- ✅ Automated monitoring and alerts
- ✅ Documented best practices
- ✅ Model approaching theoretical limit of dataset

---

## 12. References and Further Reading

**Academic Papers:**
- "Active Learning Literature Survey" - Burr Settles (2009)
- "Deep Bayesian Active Learning" - Gal et al. (2017)
- "The Power of Ensembles for Active Learning" - Beluch et al. (2018)

**Practical Guides:**
- Label Studio Active Learning Tutorial
- Google Cloud AutoML Active Learning
- Hugging Face Active Learning Guide

**Tools:**
- modal-python: Active learning framework
- alipy: Active learning toolkit
- lightly: Active learning for computer vision

---

## Appendix: Quick Reference

**Which Strategy When:**

| Situation | Recommended Strategy |
|-----------|---------------------|
| General improvement | Low confidence (Strategy 1) |
| Confusable classes | Margin sampling (Strategy 2) |
| Users reporting errors | User feedback (Strategy 6) |
| Class imbalance | Per-class sampling (Strategy 5) |
| Diverse coverage needed | Cluster diversity (Strategy 4) |
| Multi-label future | Entropy-based (Strategy 3) |
| Model comparison | Disagreement (Strategy 7) |

**Weekly Checklist:**
1. ✅ Run selection script (Monday)
2. ✅ Review selected batch for quality
3. ✅ Send to annotators
4. ✅ Monitor annotation progress
5. ✅ Quality check (Friday)
6. ✅ Add to training pool
7. ✅ Update metrics dashboard

**Next Steps:**
- Implement selection strategies (Week 1-2)
- Test on historical data (Week 3)
- Deploy automated pipeline (Week 4)
- Start first active learning cycle (Month 2)
