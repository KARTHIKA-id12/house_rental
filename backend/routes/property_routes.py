from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from models import db, Property, User
from flask_login import login_required, current_user
from utils.validators import validate_property_data
from models import Booking

property_bp = Blueprint('property', __name__)

@property_bp.route('/owner/dashboard')
@login_required
def owner_dashboard():
    if current_user.role != 'owner' and current_user.role != 'admin':
        flash('Unauthorized'); return redirect(url_for('auth.login'))
    my_props = Property.query.filter_by(owner_id=current_user.id).all()
    owner_prop_ids = [p.id for p in my_props]
    pending = Booking.query.filter(Booking.property_id.in_(owner_prop_ids)).order_by(Booking.created_at.desc()).all()
    return render_template('owner_dashboard.html', properties=my_props, pending_bookings=pending)

@property_bp.route('/add', methods=['GET','POST'])
@login_required
def add_property():
    if current_user.role != 'owner':
        flash('Only owners can add properties'); return redirect(url_for('auth.login'))
    if request.method == 'POST':
        data = request.get_json() or request.form
        errors = validate_property_data(data)
        if errors:
            return jsonify({'status':'error','errors':errors}), 400
        # Make new properties visible to tenants immediately
        p = Property(title=data.get('title'), description=data.get('description'), city=data.get('city'), locality=data.get('locality'), rent=float(data.get('rent') or 0), area=float(data.get('area') or 0), rooms=int(data.get('rooms') or 1), bathrooms=int(data.get('bathrooms') or 1), furnishing=data.get('furnishing'), pet_friendly=bool(data.get('pet_friendly')=='on'), availability_date=data.get('availability_date'), owner_id=current_user.id, approved=True)
        db.session.add(p); db.session.commit()
        return jsonify({'status':'ok','message':'Property submitted for approval'})
    return render_template('add_property.html')

@property_bp.route('/list')
@login_required
def list_properties():
    # basic filters: city, min_rent, max_rent, rooms, furnishing
    city = request.args.get('city'); min_rent = request.args.get('min_rent'); max_rent = request.args.get('max_rent')
    rooms = request.args.get('rooms'); furnishing = request.args.get('furnishing')
    q = Property.query.filter_by(approved=True)
    if city: q = q.filter(Property.city.ilike(f'%{city}%'))
    if min_rent: q = q.filter(Property.rent >= float(min_rent))
    if max_rent: q = q.filter(Property.rent <= float(max_rent))
    if rooms: q = q.filter(Property.rooms == int(rooms))
    if furnishing: q = q.filter(Property.furnishing.ilike(f'%{furnishing}%'))
    page = int(request.args.get('page', 1))
    per_page = 9
    props = q.order_by(Property.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    return render_template('property_list.html', properties=props.items, page=page, pages=props.pages)

@property_bp.route('/<int:pid>')
@login_required
def view_property(pid):
    p = Property.query.get_or_404(pid)
    return render_template('property_view.html', p=p)

@property_bp.route('/<int:pid>/edit', methods=['GET','POST'])
@login_required
def edit_property(pid):
    p = Property.query.get_or_404(pid)
    if current_user.id != p.owner_id:
        flash('Unauthorized'); return redirect(url_for('property.view_property', pid=pid))
    if request.method == 'POST':
        data = request.get_json() or request.form
        p.title = data.get('title'); p.description = data.get('description'); p.city = data.get('city')
        p.rent = float(data.get('rent') or p.rent); p.area = float(data.get('area') or p.area)
        p.rooms = int(data.get('rooms') or p.rooms); p.bathrooms = int(data.get('bathrooms') or p.bathrooms)
        p.furnishing = data.get('furnishing'); p.pet_friendly = bool(data.get('pet_friendly')=='on')
        db.session.commit()
        return jsonify({'status':'ok','message':'Updated'})
    return render_template('edit_property.html', p=p)

@property_bp.route('/<int:pid>/delete', methods=['POST'])
@login_required
def delete_property(pid):
    p = Property.query.get_or_404(pid)
    if current_user.id != p.owner_id and current_user.role != 'admin':
        return jsonify({'status':'error','message':'Unauthorized'}), 403
    db.session.delete(p); db.session.commit()
    return jsonify({'status':'ok','message':'Deleted'})
