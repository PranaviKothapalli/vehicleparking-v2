from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# User model
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String, default='user')

    reservations = db.relationship('Reservedspot', backref='user', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'username': self.username,
            'email': self.email,
            'role': self.role
        }


# ParkingLot model
class Parkinglot(db.Model):
    __tablename__ = 'parkinglot'
    id = db.Column(db.Integer, primary_key=True)
    full_address = db.Column(db.String(200), nullable=False)
    landmark = db.Column(db.String(150), nullable=False)
    pin_code = db.Column(db.String(10), nullable=False)
    price_per_hour = db.Column(db.Float, nullable=False)
    total_spots = db.Column(db.Integer, nullable=False)

    spots = db.relationship('Parkingspot', backref='lot', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'landmark': self.landmark,
            'full_address': self.full_address,
            'pin_code': self.pin_code,
            'price_per_hour': self.price_per_hour,
            'total_spots': self.total_spots,
            'spots': [spot.to_dict() for spot in self.spots]  
        }


# ParkingSpot model
class Parkingspot(db.Model):
    __tablename__ = 'parkingspot'
    id = db.Column(db.Integer, primary_key=True)
    spot_name = db.Column(db.String(5), nullable=False)
    lot_id = db.Column(db.Integer, db.ForeignKey('parkinglot.id'), nullable=False)
    status = db.Column(db.String(10), default='Vacant') 

    reservations = db.relationship('Reservedspot', backref='spot', lazy=True)
    

    def to_dict(self):
        return {
            'id': self.id,
            'spot_name': self.spot_name,
            'status': self.status,
            'lot_id': self.lot_id
        }

# Reservation model
class Reservedspot(db.Model):
    __tablename__ = 'reservedspot'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parkingspot.id'), nullable=False)
    vehicle_number = db.Column(db.String(20), nullable=False)
    check_in_time = db.Column(db.DateTime, default=datetime.now, nullable=False)
    check_out_time = db.Column(db.DateTime, nullable=True)
    parking_cost = db.Column(db.Float, nullable=True)
    active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'spot_id': self.spot_id,
            'vehicle_number': self.vehicle_number,
            'check_in_time': self.check_in_time,
            'check_out_time': self.check_out_time,
            'parking_cost': self.parking_cost,
            'active': self.active,
            'spot': self.spot.to_dict()  
        }




    