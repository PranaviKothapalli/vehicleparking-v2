from .workers import app as celery
from .emails import send_mail
from backend.models import User, Parkinglot, Parkingspot, Reservedspot
from backend.app import app as flask_app
import os
from datetime import datetime, timedelta
from celery.schedules import crontab
from jinja2 import Template

@celery.on_after_finalize.connect
def set_up_daily_alert(sender, **kwargs):
    sender.add_periodic_task(
        crontab(hour=20, minute=33),  # Run every minute for debugging
        send_daily_alert.s(),
        name="send_daily_alert"
    )

@celery.on_after_finalize.connect
def set_up_monthly_alert(sender, **kwargs):
    sender.add_periodic_task(
        crontab(day_of_month='30', hour=20, minute=33), 
        send_monthly_mail.s(),
        name="send_monthly_alert"
    )

@celery.task
def send_daily_alert():
    print("send_daily_alert triggered")
    with flask_app.app_context():
        # Get all users who have active reservations
        active_user_ids = {
            reservation.user_id
            for reservation in Reservedspot.query.filter_by(active=True).all()
            }
        all_users = User.query.all()
        for user in all_users:
            # Send reminder to users who don't have active reservations and are regular users
            
                email_content = f"Hello {user.name},\n\nThis is a reminder to book your parking spot today.\n\nBest regards,\nParking App Team"
                send_mail(
                    to=user.email,
                    sub="Parking Reservation Reminder",
                    message=email_content
                )
        return "Daily notifications have been dispatched to all eligible users!"

@celery.task
def send_monthly_mail():
    with flask_app.app_context():
        print("send_monthly_mail triggered")

        one_month_ago = datetime.now() - timedelta(days=30)
        all_users = User.query.filter(User.role != 'admin').all()

        for user in all_users:
            user_reservations = Reservedspot.query.filter(
                Reservedspot.user_id == user.id,
                Reservedspot.check_in_time >= one_month_ago
            ).all()

            if not user_reservations:
                continue  # Skip if user has no reservations this month

            total_cost = sum(r.parking_cost or 0 for r in user_reservations)
            lot_counts = {}
            for r in user_reservations:
                lot_name = r.spot.lot.landmark
                lot_counts[lot_name] = lot_counts.get(lot_name, 0) + 1

            most_used_lot = max(lot_counts, key=lot_counts.get) if lot_counts else "N/A"

            # HTML report using Jinja2
            html_template = Template("""
                <h2>Hello {{ name }},</h2>
                <p>Here is your monthly parking activity summary:</p>
                <ul>
                    <li><strong>Total Reservations:</strong> {{ total }}</li>
                    <li><strong>Total Amount Spent:</strong> ₹{{ cost }}</li>
                    <li><strong>Most Used Parking Lot:</strong> {{ lot }}</li>
                </ul>
                <br/>
                <p>Thank you for using our service!</p>
            """)

            html_message = html_template.render(
                name=user.name,
                total=len(user_reservations),
                cost=total_cost,
                lot=most_used_lot
            )

            send_mail(
                to=user.email,
                sub="Your Monthly Parking Activity Report",
                message=html_message,
                html=True
            )

        return "Monthly reports have been sent to all users."

@celery.task
def export_parking_data_user(user_email):
    with flask_app.app_context():
        user = User.query.filter_by(email=user_email).first()
        if not user:
            return "User not found!"

        reservations = Reservedspot.query.filter_by(user_id=user.id).all()
        if not reservations:
            return "No reservations found for this user."

        csv_file_name = f'{user.name.replace(" ", "_")}_reservations.csv'
        try:
            with open(csv_file_name, 'w') as file:
                file.write("Lot,Spot,Vehicle Number,Check In,Check Out,Cost,Status\n")
                for reservation in reservations:
                    spot = reservation.spot
                    lot = spot.lot
                    check_in = reservation.check_in_time.strftime('%d-%m-%Y %H:%M') if reservation.check_in_time else "N/A"
                    check_out = reservation.check_out_time.strftime('%d-%m-%Y %H:%M') if reservation.check_out_time else "N/A"
                    status = "Active" if reservation.active else "Completed"
                    file.write(f"{lot.landmark},{spot.spot_name},{reservation.vehicle_number},{check_in},{check_out},{reservation.parking_cost},{status}\n")

            email_body = f"Dear {user.name}, your parking reservation history is attached as a CSV."
            send_mail(
                to=user_email,
                sub="Your Parking Reservation History",
                message=email_body,
                file=csv_file_name
            )
        except Exception as error:
            return str(error)
        finally:
            if os.path.exists(csv_file_name):
                os.remove(csv_file_name)
        return "User reservation data export and email completed!"
