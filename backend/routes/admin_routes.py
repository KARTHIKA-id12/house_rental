from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from models import db, Property, User, Booking
from flask_login import login_required, current_user

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Unauthorized'); return redirect(url_for('auth.login'))
    users = User.query.all(); properties = Property.query.all(); bookings = Booking.query.all()
    stats = {'users': len(users), 'properties': len(properties), 'bookings': len(bookings)}
    return render_template('admin_dashboard.html', users=users, properties=properties, bookings=bookings, stats=stats)

@admin_bp.route('/properties/<int:pid>/approve', methods=['POST'])
@login_required
def approve_property(pid):
    if current_user.role != 'admin':
        return jsonify({'status':'error','message':'Unauthorized'}), 403
    p = Property.query.get_or_404(pid)
    p.approved = True
    db.session.commit()
    return jsonify({'status':'ok','message':'Property approved'})
