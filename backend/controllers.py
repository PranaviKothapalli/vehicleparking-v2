from backend.models import db, User, Parkinglot, Parkingspot, Reservedspot
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token, current_user
from flask_restful import Resource
from datetime import datetime
from math import ceil
from functools import wraps


def role_required(required_role):
    def wrapper(fn):
        @wraps(fn)
        @jwt_required()
        def decorator(*args, **kwargs):
            if current_user.role != required_role:
                return jsonify(msg="Access denied: insufficient role"), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper
# ---------- AUTHENTICATION ----------
class User_register(Resource):
    def post(self):
        data = request.get_json()
        name = data.get('name')
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        if not email or not name or not password:
            return {'msg': "Please provide all required information!"}, 400
        user = User(email=email, name=name, username=username, password=password, role='user')
        db.session.add(user)
        db.session.commit()
        return {'msg': "Successfully Registered!"}, 200

class Login(Resource):
    def post(self):
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        try:
            user = User.query.filter_by(email=email).first()
            if user.password != password:
                return {'msg': 'Invalid credentials'}, 400
            access_token = create_access_token(identity=user.email)
            return {
                'msg': 'Login successful',
                'token': access_token,
                'user': {
                    'id': user.id,
                    'name': user.name,
                    'email': user.email,
                    'role': user.role  
                }
            }, 200
        except Exception as err:
            return {"error": str(err)}

def is_admin():
    identity = get_jwt_identity()
    user = User.query.filter_by(email=identity).first()
    return user and user.role == 'admin'

# ---------- ADMIN DASHBOARD ----------
class AdminDashboard(Resource):
    @jwt_required()
    def get(self):
        if not is_admin():
            return {'msg': 'Unauthorized'}, 403

        try:
            # Summary
            summary = {
                'total_users': User.query.count(),
                'total_parking_lots': Parkinglot.query.count(),
                'total_parking_spots': Parkingspot.query.count(),
                'total_reservations': Reservedspot.query.count()
            }

            # Parking Lots & Spots
            lots_data = []
            for lot in Parkinglot.query.all():
                spots = Parkingspot.query.filter_by(lot_id=lot.id).all()
                spot_list = []
                for s in spots:
                    spot_list.append({
                        'id': s.id,
                        'spot_name': s.spot_name,  # ✅ CORRECT field
                        'status': s.status
                    })

                lots_data.append({
                    'id': lot.id,
                    'landmark': lot.landmark,
                    'address': lot.full_address,
                    'pin_code': lot.pin_code,
                    'price_per_hour': lot.price_per_hour,
                    'total_spots': lot.total_spots,
                    'spots': spot_list
                })

            # Reservations
            reservations_data = []
            reservations = Reservedspot.query.order_by(Reservedspot.check_in_time.desc()).all()
            for r in reservations:
                try:
                    if not r.spot or not r.user:
                        continue

                    lot = r.spot.lot
                    reservations_data.append({
                        'id': r.id,
                        'user_name': r.user.name,
                        'user_email': r.user.email,
                        'vehicle_number': r.vehicle_number,
                        'spot_id': r.spot.id,
                        'spot_name': r.spot.spot_name,  # ✅ CORRECTED
                        'landmark': lot.landmark if lot else 'Unknown',
                        'lot_id': lot.id if lot else None,
                        'check_in_time': r.check_in_time.isoformat() if r.check_in_time else None,
                        'check_out_time': r.check_out_time.isoformat() if r.check_out_time else None,
                        'parking_cost': r.parking_cost if not r.active and r.parking_cost is not None else '-',
                        'active': r.active
                    })
                except Exception as e:
                    print(f"[Reservation Error] ID {r.id}: {e}")
                    continue

            return {
                'msg': 'Welcome Admin Dashboard',
                'summary': summary,
                'parking_lots': lots_data,
                'reservations': reservations_data
            }, 200

        except Exception as e:
            import traceback
            traceback.print_exc()
            return {'msg': 'Server error', 'error': str(e)}, 500


# ----------  Admin_dashboard ,MANAGE USERS ----------
class ManageUsers(Resource):
    @jwt_required()
    def get(self):
        if not is_admin():
            return {'msg': 'Unauthorized'}, 403

        users = User.query.all()
        result = []

        for user in users:
            result.append({
                'id': user.id,
                'name': user.name,
                'email': user.email,
                'username': user.username,
                'role': user.role
            })

        return {'users': result}, 200


# ---------- USER CRUD ----------
class UserDashboard(Resource):
    @jwt_required()
    def get(self):
        identity = get_jwt_identity()
        user = User.query.filter_by(email=identity).first()
        if not user:
            return jsonify({'reservations': []})

        reservations = Reservedspot.query.filter_by(user_id=user.id).order_by(Reservedspot.check_in_time.desc()).all()
        result = []

        for r in reservations:
            spot = Parkingspot.query.get(r.spot_id)
            if not spot:
                continue  # Skip broken reservation
            lot = Parkinglot.query.get(spot.lot_id)
            result.append({
                "id": r.id,
                "location": lot.landmark if lot else "Unknown",
                "spot_name": spot.spot_name,
                "check_in_time": r.check_in_time.isoformat() if r.check_in_time else None,
                "check_out_time": r.check_out_time.isoformat() if r.check_out_time else None,
                "parking_cost": r.parking_cost or 0,
                "status": "Active" if r.active else "Released"
            })

        return {"reservations": result}

    @jwt_required()
    def post(self):
        data = request.get_json()
        user_id = data.get('user_id')
        spot_id = data.get('spot_id')
        lot_id = data.get('lot_id')
        vehicle_number = data.get('vehicle_number')
        cost = data.get('cost')

        if not all([user_id, spot_id, vehicle_number]):
            return {'error': 'Missing required fields'}, 400

        # Create reservation
        new_reservation = Reservedspot(
            user_id=user_id,
            spot_id=spot_id,
            check_in_time=datetime.now(),
            active=True,
            parking_cost=cost,
            vehicle_number=vehicle_number  # <-- Add this field in your Reservedspot model
        )

        db.session.add(new_reservation)
        db.session.commit()

        return {'message': 'Spot successfully booked', 'reservation_id': new_reservation.id}, 201

    @jwt_required()
    def put(self, user_id):
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404
        data = request.get_json()
        for field in ['username', 'email', 'password', 'role']:
            if data.get(field):
                setattr(user, field, data[field])
        db.session.commit()
        return {'msg': 'User updated successfully', 'user': user.to_dict()}, 200

    @jwt_required()
    def delete(self, user_id):
        user = User.query.get(user_id)
        if not user:
            return {'message': 'User not found'}, 404
        db.session.delete(user)
        db.session.commit()
        return {'message': 'User deleted successfully'}, 200


# ---------- PARKING LOT CRUD ----------
class parkinglot(Resource):
    @jwt_required()
    def get(self, lot_id=None):
        if lot_id:
            lot = Parkinglot.query.get(lot_id)
            if lot:
                return {'message': 'Lot found', 'lot': lot.to_dict()}, 200
            return {'message': 'Lot not found'}, 404
        lots = Parkinglot.query.all()
        return {'lots': [lot.to_dict() for lot in lots]}, 200

    @jwt_required()
    def post(self):
        data = request.get_json()
        lot = Parkinglot(
            landmark=data.get('landmark'),
            full_address=data.get('full_address'),
            pin_code=data.get('pin_code'),
            price_per_hour=data.get('price_per_hour'),
            total_spots=data.get('total_spots')
        )
        db.session.add(lot)
        db.session.commit()
        for i in range(1, lot.total_spots + 1):
            spot = Parkingspot(spot_name=f"S{i}", status='Vacant', lot_id=lot.id)
            db.session.add(spot)
        db.session.commit()
        return {'message': 'Lot created', 'lot': lot.to_dict()}, 201

    @jwt_required()
    def put(self, lot_id):
        lot = Parkinglot.query.get(lot_id)
        if not lot:
            return {'message': 'Lot not found'}, 404
        data = request.get_json()
        old_total = lot.total_spots
        lot.landmark = data.get('landmark', lot.landmark)
        lot.full_address = data.get('full_address', lot.full_address)
        lot.pin_code = data.get('pin_code', lot.pin_code)
        lot.price_per_hour = data.get('price_per_hour', lot.price_per_hour)
        lot.total_spots = data.get('total_spots', old_total)

        if lot.total_spots > old_total:
            for i in range(old_total + 1, lot.total_spots + 1):
                db.session.add(Parkingspot(spot_name=f"S{i}", status='Vacant', lot_id=lot.id))
        elif lot.total_spots < old_total:
            to_remove = Parkingspot.query.filter_by(lot_id=lot.id).order_by(Parkingspot.id.desc()).limit(old_total - lot.total_spots).all()
            for s in to_remove:
                db.session.delete(s)

        db.session.commit()
        return {'message': 'Lot updated'}, 200

    @jwt_required()
    def delete(self, lot_id):
        lot = Parkinglot.query.get(lot_id)
        if not lot:
            return {'message': 'Lot not found'}, 404

        # Step 1: Check if any spot in this lot has an active reservation
        for spot in lot.spots:
            reserved = Reservedspot.query.filter_by(spot_id=spot.id, active=True).first()
            if reserved:
                return {'message': 'Cannot delete lot. One or more spots are reserved.'}, 400

        # Step 2: Delete all spots and then the lot
        Parkingspot.query.filter_by(lot_id=lot_id).delete()
        db.session.delete(lot)
        db.session.commit()
        return {'message': 'Lot deleted'}, 200

# ---------- PARKING SPOT CRUD ----------
class parkingspot(Resource):
    @jwt_required()
    def get(self, spot_id):
        spot = Parkingspot.query.get(spot_id)
        if spot:
            return {'message': 'Spot found', 'spot': spot.to_dict()}, 200
        return {'message': 'Spot not found'}, 404
    
    @jwt_required()
    def delete(self, spot_id):
        try:
            spot = Parkingspot.query.get(spot_id)
            if not spot:
                return {'message': 'Spot not found'}, 404

            # Check if there are any existing reservations
            if spot.reservations:  # If any reservations exist
                return {'message': 'Cannot delete spot with active or past reservations'}, 400

            lot = Parkinglot.query.get(spot.lot_id)
            db.session.delete(spot)
            db.session.commit()

            if lot:
                lot.total_spots = Parkingspot.query.filter_by(lot_id=lot.id).count()
                db.session.commit()

            return {'message': 'Spot deleted and total spots updated'}, 200
        except Exception as e:
            import traceback
            traceback.print_exc()
            return {'error': str(e)}, 500
        
# ---------- RESERVED SPOTS CRUD ----------
class Reservedspots(Resource):

    @jwt_required()
    def get(self):
        identity = get_jwt_identity()
        user = User.query.filter_by(email=identity).first()
        if not user:
            return {'message': 'Invalid user'}, 404

        reservations = Reservedspot.query.filter_by(user_id=user.id).order_by(
            Reservedspot.check_in_time.desc()).all()

        result = []
        for r in reservations:
            spot = r.spot
            lot = spot.lot

            result.append({
                'id': r.id,
                'spot_id': spot.id,
                'spot_name': spot.spot_name,
                'location': lot.landmark,
                'price_per_hour': lot.price_per_hour,  # ✅ Required for Vue to calculate cost
                'check_in_time': r.check_in_time.strftime('%Y-%m-%d %H:%M'),
                'check_out_time': r.check_out_time.strftime('%Y-%m-%d %H:%M') if r.check_out_time else None,
                'parking_cost': r.parking_cost,
                'vehicle_number': r.vehicle_number,
                'status': 'Active' if r.active else 'Completed'
            })

        return {'reservations': result}, 200

    
    @jwt_required()
    def post(self):
        data = request.get_json()
        user_id = data.get('user_id')
        spot_id = data.get('spot_id')
        lot_id = data.get('lot_id')  
        vehicle_number = data.get('vehicle_number')

        # Step 1: Validate required fields
        if not all([user_id, spot_id, vehicle_number]):
            return {'error': 'Missing required fields'}, 400

        # Step 2: Get the spot from DB
        spot = Parkingspot.query.get(spot_id)
        if not spot:
            return {'error': 'Invalid parking spot'}, 404

        # Step 3: Get the lot from DB using spot.lot_id
        lot = Parkinglot.query.get(lot_id)
        if not lot:
            return {'error': 'Associated parking lot not found'}, 404

        # Step 4: Get cost per hour from lot
        cost = lot.price_per_hour  # Ensure this column exists in your Parkinglot model

        # Step 5: Create reservation
        new_reservation = Reservedspot(
            user_id=user_id,
            spot_id=spot_id,
            check_in_time=datetime.now(),
            active=True,
            parking_cost=cost,
            vehicle_number=vehicle_number
            
        )
        spot.status = 'Occupied'

        db.session.add(new_reservation)
        db.session.commit()

        return {
            'message': 'Spot successfully booked',
            'reservation_id': new_reservation.id,
            'cost_per_hour': cost
        }, 201


        
    @jwt_required()
    def put(self, reservedspot_id):
        try:
            reservation = Reservedspot.query.get(reservedspot_id)
            if not reservation:
                return {'message': 'Reservation not found'}, 404

            if not reservation.active:
                return {'message': 'Spot already released'}, 400

            reservation.check_out_time = datetime.now()
            reservation.active = False

            check_in = reservation.check_in_time
            check_out = reservation.check_out_time

            if check_out <= check_in:
                return {'message': 'Invalid checkout time'}, 400

            # ✅ Get price per hour
            lot = reservation.spot.lot
            try:
                price_per_hour = float(lot.price_per_hour)
            except (TypeError, ValueError):
                return {'message': 'Invalid or missing price per hour'}, 500

            # ✅ Calculate time difference in seconds
            duration_seconds = (check_out - check_in).total_seconds()

            # ✅ Convert to hours safely (avoid NaN)
            cost = round((duration_seconds / 3600.0) * price_per_hour, 2)

            # ✅ Enforce minimum charge of 0.25 hour
            minimum_cost = round(0.25 * price_per_hour, 2)
            if cost < minimum_cost:
                cost = minimum_cost

            # ✅ Save and return
            reservation.parking_cost = cost
            reservation.spot.status = 'Vacant'

            db.session.commit()

            return {
                'message': 'Spot released successfully',
                'cost': cost,
                'check_in_time': check_in.strftime('%Y-%m-%d %H:%M'),
                'check_out_time': check_out.strftime('%Y-%m-%d %H:%M')
            }

        except Exception as e:
            print("Error releasing spot:", str(e))
            return {'message': 'Failed to release spot', 'error': str(e)}, 500




    @jwt_required()
    def delete(self, reservedspot_id):
        reservation = Reservedspot.query.get(reservedspot_id)
        if not reservation:
            return {'message': 'Reservation not found'}, 404

        db.session.delete(reservation)
        db.session.commit()
        return {'message': 'Reservation deleted successfully'}, 200
    

# ---------- ADMIN SUMMARY FOR CHARTS ----------
class AdminSummary(Resource):
    @jwt_required()
    def get(self):
        lots = Parkinglot.query.all()

        chart_data = {
            'lots': [],
            'occupied': 0,
            'vacant': 0,
            'bookings_per_lot': []
        }

        for lot in lots:
            # All spot IDs in this lot
            spot_ids = [spot.id for spot in lot.spots]

            # Count active reservations in those spots
            occupied_spots = Reservedspot.query.filter(
                Reservedspot.spot_id.in_(spot_ids),
                Reservedspot.active == True
            ).count()

            total_spots = len(spot_ids)
            vacant_spots = total_spots - occupied_spots

            # Count all bookings (active + past)
            total_bookings = Reservedspot.query.filter(
                Reservedspot.spot_id.in_(spot_ids)
            ).count()

            chart_data['lots'].append(lot.landmark)
            chart_data['bookings_per_lot'].append(total_bookings)
            chart_data['occupied'] += occupied_spots
            chart_data['vacant'] += vacant_spots

        return chart_data, 200


# ---------- USER SUMMARY FOR CHARTS ----------
class UserSummary(Resource):
    @jwt_required()
    def get(self):
        identity = get_jwt_identity()
        user = User.query.filter_by(email=identity).first()
        if not user:
            return {'msg': 'User not found'}, 404

        reservations = Reservedspot.query.filter_by(user_id=user.id).all()

        summary = {
            'lots': [],
            'bookings_per_lot': {},
            'occupied': 0,
            'vacant': 0
        }

        for res in reservations:
            if res.spot and res.spot.lot:
                lot_name = res.spot.lot.landmark

                if lot_name not in summary['bookings_per_lot']:
                    summary['bookings_per_lot'][lot_name] = 0
                summary['bookings_per_lot'][lot_name] += 1

                if res.active:
                    summary['occupied'] += 1
                else:
                    summary['vacant'] += 1

        summary['lots'] = list(summary['bookings_per_lot'].keys())
        summary['bookings'] = list(summary['bookings_per_lot'].values())

        return summary, 200
