from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from models import db, Booking, Property, User
from flask_login import login_required, current_user

booking_bp = Blueprint('booking', __name__)

@booking_bp.route('/tenant/dashboard')
@login_required
def tenant_dashboard():
    if current_user.role != 'tenant' and current_user.role != 'admin':
        flash('Unauthorized'); return redirect(url_for('auth.login'))
    # show quick links and user's bookings
    bookings = Booking.query.filter_by(tenant_id=current_user.id).all()
    return render_template('tenant_dashboard.html', bookings=bookings)

@booking_bp.route('/request/<int:pid>', methods=['POST'])
@login_required
def request_booking(pid):
    if current_user.role != 'tenant':
        return jsonify({'status':'error','message':'Only tenants can book'}), 403
    p = Property.query.get_or_404(pid)
    b = Booking(property_id=pid, tenant_id=current_user.id, status='requested')
    db.session.add(b); db.session.commit()
    # notify owner (placeholder)
    if request.is_json:
        return jsonify({'status':'ok','message':'Booking requested'})
    flash('Booking requested')
    return redirect(url_for('property.view_property', pid=pid))

@booking_bp.route('/<int:bid>/action', methods=['POST'])
@login_required
def action_booking(bid):
    b = Booking.query.get_or_404(bid)
    p = b.property
    if current_user.role != 'owner' or p.owner_id != current_user.id:
        return jsonify({'status':'error','message':'Unauthorized'}), 403
    action = request.args.get('act')
    if action == 'approve':
        b.status = 'approved'
    else:
        b.status = 'rejected'
    db.session.commit()
    if request.is_json:
        return jsonify({'status':'ok','message':f'Booking {b.status}'})
    flash(f'Booking {b.status}')
    return redirect(url_for('property.owner_dashboard'))

@booking_bp.route('/my')
@login_required
def my_bookings():
    if current_user.role == 'tenant':
        bookings = Booking.query.filter_by(tenant_id=current_user.id).all()
    elif current_user.role == 'owner':
        # show bookings for owner's properties
        owner_props = [p.id for p in current_user.properties]
        bookings = Booking.query.filter(Booking.property_id.in_(owner_props)).all()
    else:
        bookings = Booking.query.all()
    return render_template('bookings.html', bookings=bookings)
