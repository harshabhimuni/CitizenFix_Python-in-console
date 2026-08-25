import os
import uuid
from functools import wraps
from datetime import datetime, timezone
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from app.models import db, Complaint, StatusHistory, User

officer_bp = Blueprint('officer', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def officer_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_officer:
            flash('Access restricted. Municipal Officer credentials required.', 'danger')
            return redirect(url_for('citizen.dashboard'))
        return f(*args, **kwargs)
    return decorated_function


@officer_bp.route('/dashboard')
@officer_required
def dashboard():
    status_filter = request.args.get('status', 'all')
    category_filter = request.args.get('category', 'all')
    priority_filter = request.args.get('priority', 'all')
    duplicates_filter = request.args.get('duplicates', 'all')

    query = Complaint.query

    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    if category_filter != 'all':
        query = query.filter_by(category=category_filter)
    if priority_filter != 'all':
        query = query.filter_by(priority=priority_filter)

    if duplicates_filter == 'exclude':
        query = query.filter(Complaint.duplicate_of_id.is_(None))
    elif duplicates_filter == 'only':
        query = query.filter(Complaint.duplicate_of_id.isnot(None))

    complaints = query.order_by(Complaint.created_at.desc()).all()

    # Aggregate KPI Metrics
    all_complaints = Complaint.query.all()
    kpi = {
        'total': len(all_complaints),
        'pending': sum(1 for c in all_complaints if c.status == 'Pending'),
        'high_priority': sum(1 for c in all_complaints if c.priority == 'High' and c.status != 'Resolved'),
        'duplicates': sum(1 for c in all_complaints if c.duplicate_of_id is not None)
    }

    return render_template(
        'officer/dashboard.html',
        complaints=complaints,
        kpi=kpi,
        current_status=status_filter,
        current_category=category_filter,
        current_priority=priority_filter,
        current_duplicates=duplicates_filter,
        google_maps_key=current_app.config['GOOGLE_MAPS_API_KEY']
    )


@officer_bp.route('/complaint/<int:id>')
@officer_required
def complaint_detail(id):
    complaint = db.get_or_404(Complaint, id)
    return render_template(
        'officer/detail.html',
        complaint=complaint,
        google_maps_key=current_app.config['GOOGLE_MAPS_API_KEY']
    )


@officer_bp.route('/complaint/<int:id>/update-status', methods=['POST'])
@officer_required
def update_status(id):
    complaint = db.get_or_404(Complaint, id)

    new_status = request.form.get('status', '').strip()
    note = request.form.get('note', '').strip()

    valid_statuses = ['Pending', 'In Progress', 'Resolved', 'Rejected']
    if new_status not in valid_statuses:
        flash('Invalid status selection.', 'danger')
        return redirect(url_for('officer.complaint_detail', id=id))

    # Resolution proof photo upload processing
    file = request.files.get('resolution_image')
    if file and file.filename != '':
        if allowed_file(file.filename):
            ext = file.filename.rsplit('.', 1)[1].lower()
            filename = f"resolution_{complaint.id}_{uuid.uuid4().hex[:8]}.{ext}"
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            complaint.resolution_image = f"uploads/{filename}"

    if note:
        complaint.resolution_notes = note

    old_status = complaint.status
    complaint.status = new_status
    complaint.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    # Log Status History
    history = StatusHistory(
        complaint_id=complaint.id,
        status=new_status,
        note=note or f"Status updated from {old_status} to {new_status} by Municipal Officer.",
        updated_by_id=current_user.id
    )
    db.session.add(history)

    # Cascade resolution update to linked duplicate complaints if master ticket is resolved
    if new_status == 'Resolved' and complaint.duplicates:
        for dup in complaint.duplicates:
            if dup.status != 'Resolved':
                dup.status = 'Resolved'
                dup.resolution_notes = f"Auto-resolved via master complaint #{complaint.id} resolution."
                dup.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
                dup_hist = StatusHistory(
                    complaint_id=dup.id,
                    status='Resolved',
                    note=f"Auto-resolved because primary ticket #{complaint.id} was resolved.",
                    updated_by_id=current_user.id
                )
                db.session.add(dup_hist)

    db.session.commit()

    flash(f"Complaint #{complaint.id} status successfully updated to {new_status}!", 'success')
    return redirect(url_for('officer.complaint_detail', id=id))


@officer_bp.route('/analytics')
@officer_required
def analytics():
    all_complaints = Complaint.query.all()

    # Category counts
    category_counts = {}
    for cat in current_app.config['CATEGORIES']:
        category_counts[cat] = sum(1 for c in all_complaints if c.category == cat)

    # Status counts
    status_counts = {
        'Pending': sum(1 for c in all_complaints if c.status == 'Pending'),
        'In Progress': sum(1 for c in all_complaints if c.status == 'In Progress'),
        'Resolved': sum(1 for c in all_complaints if c.status == 'Resolved'),
        'Rejected': sum(1 for c in all_complaints if c.status == 'Rejected')
    }

    # Resolution velocity metrics per category (in hours)
    cat_resolution_times = {cat: [] for cat in current_app.config['CATEGORIES']}
    for c in all_complaints:
        if c.status == 'Resolved' and c.created_at and c.updated_at:
            delta_hours = max(0.5, (c.updated_at - c.created_at).total_seconds() / 3600.0)
            if c.category in cat_resolution_times:
                cat_resolution_times[c.category].append(delta_hours)

    avg_resolution_hours = {}
    for cat, times in cat_resolution_times.items():
        if times:
            avg_resolution_hours[cat] = round(sum(times) / len(times), 1)
        else:
            avg_resolution_hours[cat] = 0.0

    return render_template(
        'officer/analytics.html',
        category_counts=category_counts,
        status_counts=status_counts,
        avg_resolution_hours=avg_resolution_hours
    )


@officer_bp.route('/complaint/<int:id>/delete', methods=['POST'])
@officer_required
def delete_complaint(id):
    complaint = db.get_or_404(Complaint, id)

    # If any tickets reference this complaint as master duplicate, clear reference
    for dup in complaint.duplicates:
        dup.duplicate_of_id = None

    db.session.delete(complaint)
    db.session.commit()

    flash(f"Complaint Ticket #{id} has been permanently deleted from the system.", "success")
    return redirect(url_for('officer.dashboard'))


@officer_bp.route('/remove-duplicates', methods=['POST'])
@officer_required
def remove_duplicates():
    duplicates = Complaint.query.filter(Complaint.duplicate_of_id.isnot(None)).all()
    count = len(duplicates)

    if count == 0:
        flash("No duplicate complaint items were found in the system.", "info")
        return redirect(url_for('officer.dashboard'))

    for dup in duplicates:
        db.session.delete(dup)

    db.session.commit()

    flash(f"Successfully removed {count} duplicate complaint item(s) from the system!", "success")
    return redirect(url_for('officer.dashboard'))

