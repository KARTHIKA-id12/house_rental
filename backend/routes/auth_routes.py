from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from models import db, User
from flask_login import login_user, logout_user, login_required, current_user

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json() or request.form
        name = data.get('name'); email = data.get('email'); password = data.get('password'); role = data.get('role','tenant')
        if User.query.filter_by(email=email).first():
            return jsonify({'status':'error','message':'Email already exists'}), 400
        u = User(name=name, email=email, role=role)
        u.set_password(password)
        db.session.add(u); db.session.commit()
        return jsonify({'status':'ok','message':'Registered successfully'})
    return render_template('signup.html')

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        data = request.get_json() or request.form
        email = data.get('email'); password = data.get('password')
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            return jsonify({'status':'error','message':'Invalid credentials'}), 401
        login_user(user)
        dest = '/'
        if user.role == 'admin':
            dest = '/admin/dashboard'
        elif user.role == 'owner':
            dest = '/properties/owner/dashboard'
        else:
            dest = '/bookings/tenant/dashboard'
        return jsonify({'status':'ok','message':'Logged in','role':user.role,'redirect':dest})
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out')
    return redirect(url_for('auth.login'))
