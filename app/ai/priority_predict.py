import os
import joblib
import numpy as np
import logging
from sklearn.ensemble import RandomForestClassifier

logger = logging.getLogger(__name__)

MODEL_FILE = os.path.join(os.path.dirname(__file__), 'priority_model.joblib')

SEVERITY_KEYWORDS = [
    'danger', 'dangerous', 'hazard', 'hazardous', 'flooding', 'overflow',
    'overflowing', 'accident', 'injury', 'severe', 'urgent', 'emergency',
    'sparking', 'exposed', 'blocking', 'blocked', 'collapse', 'deep',
    'attack', 'bitten', 'toxic', 'smell', 'foul', 'dark', 'night'
]

CATEGORY_BASE_WEIGHTS = {
    'Water Leak': 0.8,
    'Pothole': 0.7,
    'Broken Streetlight': 0.6,
    'Stray Animal': 0.5,
    'Garbage': 0.4,
    'Other': 0.3
}

def extract_features(category: str, description: str, duplicate_count: int = 0) -> np.ndarray:
    """
    Feature Vector (6 features):
    [category_weight, text_length, keyword_count, has_high_severity_word, duplicate_count, urgent_exclamation]
    """
    desc_lower = (description or "").lower()
    
    cat_weight = CATEGORY_BASE_WEIGHTS.get(category, 0.3)
    text_length = len(desc_lower.split())
    keyword_count = sum(1 for kw in SEVERITY_KEYWORDS if kw in desc_lower)
    has_high_severity_word = 1.0 if keyword_count > 0 else 0.0
    has_exclamation = 1.0 if '!' in desc_lower or 'urgent' in desc_lower else 0.0
    
    return np.array([[
        cat_weight,
        min(text_length / 50.0, 2.0),
        min(keyword_count / 5.0, 2.0),
        has_high_severity_word,
        float(duplicate_count),
        has_exclamation
    ]])

def train_and_save_priority_model(model_path: str = MODEL_FILE):
    """
    Generate synthetic civic issue training dataset and train Scikit-Learn Random Forest Classifier.
    """
    np.random.seed(42)
    X_samples = []
    y_samples = []

    # Priority mapping: 0 -> Low, 1 -> Medium, 2 -> High
    categories = list(CATEGORY_BASE_WEIGHTS.keys())

    for _ in range(600):
        cat = np.random.choice(categories)
        cat_w = CATEGORY_BASE_WEIGHTS[cat]
        dup_count = np.random.randint(0, 8)
        kw_count = np.random.randint(0, 4)
        length = np.random.randint(5, 40)
        has_sev = 1.0 if kw_count > 0 else 0.0
        excl = float(np.random.choice([0, 1]))

        # Heuristic ground truth target label calculation
        score = (cat_w * 2.5) + (dup_count * 0.5) + (kw_count * 0.8) + (excl * 0.5)
        
        if score >= 2.6:
            label = 2  # High
        elif score >= 1.5:
            label = 1  # Medium
        else:
            label = 0  # Low

        features = [
            cat_w,
            min(length / 50.0, 2.0),
            min(kw_count / 5.0, 2.0),
            has_sev,
            float(dup_count),
            excl
        ]
        X_samples.append(features)
        y_samples.append(label)

    X = np.array(X_samples)
    y = np.array(y_samples)

    model = RandomForestClassifier(n_estimators=50, max_depth=6, random_state=42)
    model.fit(X, y)

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(model, model_path)
    logger.info(f"Successfully trained & saved priority model to {model_path}")
    return model

def load_or_get_model():
    if os.path.exists(MODEL_FILE):
        try:
            return joblib.load(MODEL_FILE)
        except Exception as e:
            logger.warning(f"Failed to load model file: {e}. Retraining...")
    return train_and_save_priority_model(MODEL_FILE)

def predict_priority(category: str, description: str, duplicate_count: int = 0) -> str:
    """
    Score priority (High/Medium/Low) based on category risk, text severity signals, and duplicate count.
    Uses trained scikit-learn model with heuristic safety fallback.
    """
    try:
        model = load_or_get_model()
        features = extract_features(category, description, duplicate_count)
        pred_class = model.predict(features)[0]

        priority_map = {0: 'Low', 1: 'Medium', 2: 'High'}
        return priority_map.get(pred_class, 'Medium')

    except Exception as e:
        logger.warning(f"Fallback to heuristic priority prediction due to: {e}")
        # Rule-based fallback
        desc_lower = (description or "").lower()
        has_hazard = any(kw in desc_lower for kw in ['danger', 'accident', 'flooding', 'urgent', 'injury'])
        
        if category in ['Water Leak', 'Broken Streetlight'] or duplicate_count >= 3 or has_hazard:
            return 'High'
        elif category in ['Pothole', 'Stray Animal'] or duplicate_count >= 1:
            return 'Medium'
        else:
            return 'Low'
