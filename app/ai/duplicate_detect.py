import math
import os
import logging
from datetime import datetime, timedelta, timezone
from PIL import Image

try:
    import imagehash
    HAS_IMAGEHASH = True
except ImportError:
    HAS_IMAGEHASH = False

logger = logging.getLogger(__name__)

def calculate_haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on the earth in meters using Haversine formula.
    """
    R = 6371000.0  # Earth radius in meters

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = math.sin(delta_phi / 2.0) ** 2 + \
        math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    distance = R * c
    return distance


def compute_image_hash(image_path: str):
    """
    Compute perceptual image hash (dhash/phash) using ImageHash library or PIL fallback.
    """
    if not image_path or not os.path.exists(image_path):
        return None

    try:
        img = Image.open(image_path).convert('L').resize((16, 16), Image.Resampling.LANCZOS)
        if HAS_IMAGEHASH:
            return imagehash.phash(img)
        else:
            # Fallback simple average hash
            pixels = list(img.getdata())
            avg = sum(pixels) / len(pixels)
            bits = "".join(['1' if p > avg else '0' for p in pixels])
            return bits
    except Exception as e:
        logger.warning(f"Error computing image hash for {image_path}: {e}")
        return None


def calculate_hash_difference(hash1, hash2) -> int:
    """
    Calculate Hamming distance between two perceptual hashes.
    Lower number means higher similarity (0 = identical).
    """
    if hash1 is None or hash2 is None:
        return 999  # Large distance if hash missing

    if HAS_IMAGEHASH and hasattr(hash1, '__sub__'):
        return hash1 - hash2

    if isinstance(hash1, str) and isinstance(hash2, str):
        # Bitwise Hamming distance for string hashes
        return sum(c1 != c2 for c1, c2 in zip(hash1, hash2))

    return 999


def check_duplicate(
    new_lat: float,
    new_lon: float,
    new_category: str,
    new_image_path: str,
    existing_complaints: list,
    max_distance_meters: float = 50.0,
    max_days: int = 30,
    hash_threshold: int = 15
) -> dict:
    """
    Check if a newly submitted complaint is a duplicate of an existing active complaint.
    
    Criteria:
    1. Geolocation distance <= max_distance_meters (default 50 meters)
    2. Submitted within max_days (default 30 days)
    3. Category match
    4. Image similarity check (hash difference <= threshold or fallback match)
    
    Returns:
        dict: {
            'is_duplicate': bool,
            'duplicate_of_id': int or None,
            'distance_meters': float or None,
            'hash_difference': int or None,
            'reason': str
        }
    """
    new_hash = compute_image_hash(new_image_path) if new_image_path else None
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    cutoff_date = now - timedelta(days=max_days)

    best_match = None
    min_geo_distance = float('inf')
    best_hash_diff = 999

    for complaint in existing_complaints:
        # Ignore resolved/rejected complaints or self
        if complaint.status in ['Resolved', 'Rejected']:
            continue

        # Ignore complaints older than cutoff
        if complaint.created_at and complaint.created_at < cutoff_date:
            continue

        # Check category match
        if complaint.category != new_category:
            continue

        # Calculate spatial distance
        dist = calculate_haversine_distance(new_lat, new_lon, complaint.latitude, complaint.longitude)

        if dist <= max_distance_meters:
            # Check perceptual image hash if image exists
            if new_hash and complaint.image_path and os.path.exists(complaint.image_path):
                existing_hash = compute_image_hash(complaint.image_path)
                hash_diff = calculate_hash_difference(new_hash, existing_hash)
                
                if hash_diff <= hash_threshold:
                    return {
                        'is_duplicate': True,
                        'duplicate_of_id': complaint.id,
                        'distance_meters': round(dist, 1),
                        'hash_difference': hash_diff,
                        'reason': f'Matched existing complaint #{complaint.id} within {round(dist, 1)}m with matching visual hash.'
                    }
            
            # Geo distance close match fallback if no image comparison fails
            if dist < min_geo_distance:
                min_geo_distance = dist
                best_match = complaint

    # If within 50m and same category, flag duplicate even if image hash is missing/borderline
    if best_match and min_geo_distance <= max_distance_meters:
        return {
            'is_duplicate': True,
            'duplicate_of_id': best_match.id,
            'distance_meters': round(min_geo_distance, 1),
            'hash_difference': None,
            'reason': f'Matched existing complaint #{best_match.id} within {round(min_geo_distance, 1)}m radius in category "{new_category}".'
        }

    return {
        'is_duplicate': False,
        'duplicate_of_id': None,
        'distance_meters': None,
        'hash_difference': None,
        'reason': 'No active duplicate complaint detected in proximity.'
    }
