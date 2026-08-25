"""
CitizenFix AI Module Package
Includes:
- Image Classification
- Duplicate Complaint Detection (Perceptual Hash + Geo Distance)
- Priority Prediction (Scikit-Learn model & feature scoring)
"""

from .classify import classify_image
from .duplicate_detect import check_duplicate, calculate_haversine_distance
from .priority_predict import predict_priority, train_and_save_priority_model

__all__ = [
    'classify_image',
    'check_duplicate',
    'calculate_haversine_distance',
    'predict_priority',
    'train_and_save_priority_model'
]
