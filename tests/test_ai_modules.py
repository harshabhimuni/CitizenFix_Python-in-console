import pytest
import os
from PIL import Image
from app.ai import classify_image, calculate_haversine_distance, check_duplicate, predict_priority
from app.models import Complaint

def test_haversine_distance_calculation():
    """Test Haversine geo-distance calculation in meters."""
    # Distance between Connaught Place (28.6139, 77.2090) and point ~100m away (28.6148, 77.2090)
    dist = calculate_haversine_distance(28.6139, 77.2090, 28.6148, 77.2090)
    assert 90.0 <= dist <= 110.0

def test_duplicate_detection_within_radius():
    """Test duplicate detection flagging a complaint within 50m radius."""
    existing_c = Complaint(
        id=101,
        category="Pothole",
        latitude=28.6139,
        longitude=77.2090,
        status="Pending",
        image_path=None
    )

    # Test point within ~15 meters
    result = check_duplicate(
        new_lat=28.6140,
        new_lon=77.2091,
        new_category="Pothole",
        new_image_path=None,
        existing_complaints=[existing_c],
        max_distance_meters=50.0
    )

    assert result['is_duplicate'] is True
    assert result['duplicate_of_id'] == 101

def test_duplicate_detection_outside_radius():
    """Test duplicate detection ignoring complaints outside 50m radius."""
    existing_c = Complaint(
        id=102,
        category="Pothole",
        latitude=28.6139,
        longitude=77.2090,
        status="Pending",
        image_path=None
    )

    # Test point ~500 meters away
    result = check_duplicate(
        new_lat=28.6180,
        new_lon=77.2140,
        new_category="Pothole",
        new_image_path=None,
        existing_complaints=[existing_c],
        max_distance_meters=50.0
    )

    assert result['is_duplicate'] is False

def test_priority_prediction_scoring():
    """Test scikit-learn priority scoring engine."""
    # High risk complaint with hazard keyword and duplicate cluster
    p1 = predict_priority(category="Water Leak", description="Severe flooding and danger of road collapse", duplicate_count=4)
    assert p1 == "High"

    # Low risk simple complaint
    p2 = predict_priority(category="Garbage", description="Small waste wrapper on grass", duplicate_count=0)
    assert p2 in ["Low", "Medium"]

def test_image_classification_interface(tmp_path):
    """Test image classification module interface."""
    # Create temporary dummy test image
    img_path = str(tmp_path / "test_pothole.jpg")
    img = Image.new('RGB', (100, 100), color='gray')
    img.save(img_path)

    result = classify_image(img_path)
    assert isinstance(result, dict)
    assert 'category' in result
    assert 'confidence' in result
    assert 'details' in result
    assert result['category'] in ['Pothole', 'Garbage', 'Water Leak', 'Broken Streetlight', 'Stray Animal', 'Other']
