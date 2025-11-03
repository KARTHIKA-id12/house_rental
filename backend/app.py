from flask import Flask
from flask_migrate import Migrate
from flask_login import LoginManager, current_user
import os
from models import db, User, Property, Booking, Message
from routes.auth_routes import auth_bp
from routes.property_routes import property_bp
from routes.booking_routes import booking_bp
from routes.admin_routes import admin_bp
from routes.ai_routes import ai_bp

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY','change_this_secret')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# register blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(property_bp, url_prefix='/properties')
app.register_blueprint(booking_bp, url_prefix='/bookings')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(ai_bp, url_prefix='/ai')

@app.before_first_request
def create_tables_and_seed():
    db.create_all()
    # seed example users/properties
    if not User.query.filter_by(email='admin@rental.com').first():
        admin = User(name='Admin', email='admin@rental.com', role='admin')
        admin.set_password('admin123')
        owner = User(name='Owner', email='owner@rental.com', role='owner')
        owner.set_password('owner123')
        tenant = User(name='Tenant', email='tenant@rental.com', role='tenant')
        tenant.set_password('tenant123')
        db.session.add_all([admin, owner, tenant])
        db.session.commit()
    # Seed at least 20 mock properties for browsing/search
    if Property.query.count() < 20:
        import random
        owner = User.query.filter_by(role='owner').first()
        cities = ['Bengaluru','Mumbai','Pune','Hyderabad','Chennai','Kolkata','Delhi']
        furnish = ['Unfurnished','Semi-Furnished','Furnished']
        titles = ['Cozy 1BHK','Spacious 2BHK','Modern 3BHK','Studio Apartment','Family Home','Corner Flat','Park View']
        for i in range(20):
            t = random.choice(titles) + f' #{i+1}'
            p = Property(
                title=t,
                description='Well maintained property in prime area',
                city=random.choice(cities),
                rent=random.randint(8000, 45000),
                area=random.randint(450, 1800),
                rooms=random.randint(1, 3),
                bathrooms=random.randint(1, 3),
                furnishing=random.choice(furnish),
                owner_id=owner.id,
                approved=True
            )
            db.session.add(p)
        db.session.commit()

@app.route('/')
def home():
    from flask import render_template
    props = Property.query.filter_by(approved=True).all()
    return render_template('home.html', properties=props)

@app.route('/features')
def features():
    from flask import render_template
    return render_template('features.html')

if __name__ == '__main__':
    app.run(debug=True)
