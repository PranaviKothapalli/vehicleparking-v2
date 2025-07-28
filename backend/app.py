import os
from flask import Flask, render_template, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_restful import Resource, Api
# from flask_caching import Cache  # Add this if you're using caching

from backend.models import db, User, Parkinglot, Parkingspot, Reservedspot
from backend.controllers import (
    User_register, Login, parkinglot, parkingspot, Reservedspots,
    AdminDashboard, ManageUsers, UserDashboard, AdminSummary, UserSummary
)

instance_path = os.path.join(os.path.dirname(__file__), 'instance')
app = Flask(__name__, instance_path=instance_path)
api = Api(app)
CORS(app, origins=["http://localhost:5173"], supports_credentials=True)

# JWT Configuration
app.config["JWT_SECRET_KEY"] = "super-secret"
jwt = JWTManager(app)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Redis & Celery Configuration
app.config["CELERY_BROKER_URL"] = "redis://localhost:6379/1"
app.config["CELERY_RESULT_BACKEND"] = "redis://localhost:6379/2"

# Cache Configuration (using Redis)
app.config["CACHE_TYPE"] = "RedisCache"
app.config["CACHE_REDIS_HOST"] = "localhost"
app.config["CACHE_REDIS_PORT"] = 6379

# Initialize Cache if you're using it
# cache = Cache(app)

# REST API Endpoints
api.add_resource(User_register, '/register')
api.add_resource(Login, '/login')
api.add_resource(AdminDashboard, '/admindashboard')
api.add_resource(ManageUsers, '/manageusers', '/manageusers/<int:user_id>')
api.add_resource(parkinglot, '/lot', '/lot/<int:lot_id>')
api.add_resource(parkingspot, '/spot', '/spot/<int:spot_id>')
api.add_resource(Reservedspots, '/reserved', '/reserved/<int:reservedspot_id>')
api.add_resource(UserDashboard, '/userdashboard', '/userdashboard/<int:user_id>')
api.add_resource(AdminSummary, "/admin/summary")
api.add_resource(UserSummary, '/user/summary')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # Auto-create admin user if not exists
        admin = User.query.filter_by(email='admin@123').first()
        if not admin:
            user = User(
                username="ADMIN",
                email='admin@123',
                name='Admin',
                password='123',
                role='admin'
            )
            db.session.add(user)
            db.session.commit()
            print('Admin Created!\nemail: admin@123, password: 123')

    app.run(debug=True, port=5000)