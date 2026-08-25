import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from app.models import Complaint
from app.ai import classify_image

api_bp = Blueprint('api', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_bp.route('/classify-image', methods=['POST'])
def api_classify():
    """
    AJAX endpoint for instant frontend AI category preview when selecting an image.
    """
    file = request.files.get('image')
    if not file or file.filename == '':
        return jsonify({'success': False, 'error': 'No image file uploaded'}), 400

    if not allowed_file(file.filename):
        return jsonify({'success': False, 'error': 'Unsupported file format'}), 400

    try:
        temp_filename = f"temp_{uuid.uuid4().hex[:8]}_{secure_filename(file.filename)}"
        temp_path = os.path.join(current_app.config['UPLOAD_FOLDER'], temp_filename)
        file.save(temp_path)

        result = classify_image(temp_path)

        # Cleanup temporary file if needed, or leave for submission
        return jsonify({
            'success': True,
            'category': result['category'],
            'confidence': round(result['confidence'] * 100, 1),
            'details': result['details'],
            'is_mock': result.get('is_mock', False)
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/complaints-geojson', methods=['GET'])
def get_complaints_geojson():
    """
    Returns complaints for map visualization.
    """
    status = request.args.get('status', 'all')
    category = request.args.get('category', 'all')
    priority = request.args.get('priority', 'all')

    query = Complaint.query

    if status != 'all':
        query = query.filter_by(status=status)
    if category != 'all':
        query = query.filter_by(category=category)
    if priority != 'all':
        query = query.filter_by(priority=priority)

    complaints = query.all()

    data = []
    for c in complaints:
        data.append({
            'id': c.id,
            'title': c.title,
            'category': c.category,
            'priority': c.priority,
            'status': c.status,
            'latitude': c.latitude,
            'longitude': c.longitude,
            'address': c.address,
            'image_url': f"/static/{c.image_path}" if c.image_path else None,
            'duplicate_of_id': c.duplicate_of_id,
            'created_at': c.created_at.strftime('%Y-%m-%d %H:%M') if c.created_at else ''
        })

    return jsonify({'success': True, 'count': len(data), 'complaints': data})
