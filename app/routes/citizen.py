import os
import uuid
from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app.models import db, Complaint, StatusHistory, Feedback
from app.ai import classify_image, check_duplicate, predict_priority

citizen_bp = Blueprint('citizen', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@citizen_bp.route('/')
@citizen_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.is_officer:
        return redirect(url_for('officer.dashboard'))

    # Citizen view: submitted complaints
    status_filter = request.args.get('status', 'all')
    category_filter = request.args.get('category', 'all')
    scope_filter = request.args.get('scope', 'my')

    all_my_complaints = Complaint.query.filter_by(user_id=current_user.id).all()
    
    # If citizen has no personal complaints, default scope to 'all' so details are visible
    if not all_my_complaints and 'scope' not in request.args:
        scope_filter = 'all'

    if scope_filter == 'all':
        query = Complaint.query
    else:
        query = Complaint.query.filter_by(user_id=current_user.id)

    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    if category_filter != 'all':
        query = query.filter_by(category=category_filter)

    complaints = query.order_by(Complaint.created_at.desc()).all()

    # Calculate summary statistics
    stats = {
        'total': len(all_my_complaints),
        'pending': sum(1 for c in all_my_complaints if c.status == 'Pending'),
        'in_progress': sum(1 for c in all_my_complaints if c.status == 'In Progress'),
        'resolved': sum(1 for c in all_my_complaints if c.status == 'Resolved')
    }

    return render_template(
        'citizen/dashboard.html',
        complaints=complaints,
        stats=stats,
        current_status=status_filter,
        current_category=category_filter,
        current_scope=scope_filter
    )


@citizen_bp.route('/complaint/submit', methods=['GET', 'POST'])
@login_required
def submit_complaint():
    if current_user.is_officer:
        flash('Municipal officers access complaints via the Officer Dashboard.', 'info')
        return redirect(url_for('officer.dashboard'))

    if request.method == 'POST':
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        latitude_str = request.form.get('latitude', '').strip()
        longitude_str = request.form.get('longitude', '').strip()
        address = request.form.get('address', '').strip() or 'Coordinates tagged on map'

        # Validation
        if not description:
            flash('Please provide a detailed description of the civic issue.', 'danger')
            return render_template('citizen/submit.html', google_maps_key=current_app.config['GOOGLE_MAPS_API_KEY'])

        try:
            latitude = float(latitude_str)
            longitude = float(longitude_str)
        except (ValueError, TypeError):
            flash('Valid GPS coordinates (latitude and longitude) are required.', 'danger')
            return render_template('citizen/submit.html', google_maps_key=current_app.config['GOOGLE_MAPS_API_KEY'])

        # Image Upload Processing
        file = request.files.get('image')
        image_rel_path = None
        saved_file_path = None

        if file and file.filename != '':
            if not allowed_file(file.filename):
                flash('Invalid image format. Allowed formats: PNG, JPG, JPEG, GIF, WEBP.', 'danger')
                return render_template('citizen/submit.html', google_maps_key=current_app.config['GOOGLE_MAPS_API_KEY'])

            ext = file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
            if not unique_filename.endswith(f".{ext}"):
                unique_filename = f"{unique_filename}.{ext}"

            upload_folder = current_app.config['UPLOAD_FOLDER']
            saved_file_path = os.path.join(upload_folder, unique_filename)
            file.save(saved_file_path)
            image_rel_path = f"uploads/{unique_filename}"

        # 1. AI Image Classification (if category not explicitly selected or confirmation requested)
        if not category or category == 'Auto-Detect':
            ai_classification = classify_image(saved_file_path)
            category = ai_classification['category']
            flash(f"AI auto-classified photo as: {category} ({int(ai_classification['confidence']*100)}% confidence)", "info")

        # 2. AI Duplicate Detection against open complaints
        open_complaints = Complaint.query.filter(Complaint.status.in_(['Pending', 'In Progress'])).all()
        dup_result = check_duplicate(
            new_lat=latitude,
            new_lon=longitude,
            new_category=category,
            new_image_path=saved_file_path,
            existing_complaints=open_complaints
        )

        duplicate_of_id = None
        duplicate_count = 0

        if dup_result['is_duplicate']:
            duplicate_of_id = dup_result['duplicate_of_id']
            # Count existing duplicates in cluster
            parent_complaint = db.session.get(Complaint, duplicate_of_id)
            if parent_complaint:
                duplicate_count = len(parent_complaint.duplicates) + 1
            flash(f"AI Alert: {dup_result['reason']} Linked to Ticket #{duplicate_of_id}.", "warning")

        # 3. AI Priority Prediction (Scikit-Learn model scoring)
        ai_priority = predict_priority(
            category=category,
            description=description,
            duplicate_count=duplicate_count
        )

        # Create Complaint
        title = f"{category} Issue near {address[:30]}"
        complaint = Complaint(
            user_id=current_user.id,
            title=title,
            category=category,
            description=description,
            image_path=image_rel_path,
            latitude=latitude,
            longitude=longitude,
            address=address,
            priority=ai_priority,
            status='Pending',
            duplicate_of_id=duplicate_of_id
        )

        db.session.add(complaint)
        db.session.flush()  # Obtain complaint.id

        # Record Initial Status History
        history = StatusHistory(
            complaint_id=complaint.id,
            status='Pending',
            note='Complaint submitted by citizen. AI classification & priority assigned.',
            updated_by_id=current_user.id
        )
        db.session.add(history)
        db.session.commit()

        flash(f'Complaint #{complaint.id} successfully submitted with AI Priority: {ai_priority}! It is now live and visible to Municipal Officers.', 'success')
        return redirect(url_for('citizen.complaint_detail', id=complaint.id))

    return render_template('citizen/submit.html', google_maps_key=current_app.config['GOOGLE_MAPS_API_KEY'])


@citizen_bp.route('/complaint/<int:id>')
@login_required
def complaint_detail(id):
    complaint = db.get_or_404(Complaint, id)

    # Permission check: citizens can view their own complaints, officers can view any
    if not current_user.is_officer and complaint.user_id != current_user.id:
        flash('Access restricted to ticket author or assigned municipal officers.', 'danger')
        return redirect(url_for('citizen.dashboard'))

    return render_template(
        'citizen/detail.html',
        complaint=complaint,
        google_maps_key=current_app.config['GOOGLE_MAPS_API_KEY']
    )


@citizen_bp.route('/complaint/<int:id>/feedback', methods=['POST'])
@login_required
def submit_feedback(id):
    complaint = db.get_or_404(Complaint, id)

    if complaint.user_id != current_user.id:
        flash('Only the reporting citizen can provide resolution feedback.', 'danger')
        return redirect(url_for('citizen.complaint_detail', id=id))

    if complaint.status != 'Resolved':
        flash('Feedback can only be submitted after the issue is resolved.', 'warning')
        return redirect(url_for('citizen.complaint_detail', id=id))

    if complaint.feedback:
        flash('Feedback has already been submitted for this complaint.', 'info')
        return redirect(url_for('citizen.complaint_detail', id=id))

    rating_str = request.form.get('rating')
    comment = request.form.get('comment', '').strip()

    try:
        rating = int(rating_str)
        if not (1 <= rating <= 5):
            raise ValueError()
    except (ValueError, TypeError):
        flash('Please select a valid rating between 1 and 5 stars.', 'danger')
        return redirect(url_for('citizen.complaint_detail', id=id))

    feedback = Feedback(
        complaint_id=complaint.id,
        rating=rating,
        comment=comment
    )

    db.session.add(feedback)
    db.session.commit()

    flash('Thank you for rating our municipal resolution service!', 'success')
    return redirect(url_for('citizen.complaint_detail', id=id))
