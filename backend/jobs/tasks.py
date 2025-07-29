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
        crontab(hour=16, minute=11),  # Run every minute for debugging
        send_daily_alert.s(),
        name="send_daily_alert"
    )

@celery.on_after_finalize.connect
def set_up_monthly_alert(sender, **kwargs):
    sender.add_periodic_task(
        crontab(day_of_month='19', hour=10, minute=35),
        send_monthly_mail.s(),
        name="send_monthly_alert"
    )

@celery.task
def send_daily_alert():
    print("send_daily_alert triggered")
    with flask_app.app_context():
        # Get all users who have active reservations
        active_reservations = Reservedspot.query.filter_by(active=True).all()
        users_with_active_reservations = {reservation.user_id for reservation in active_reservations}
        all_users = User.query.all()
        for user in all_users:
            # Send reminder to users who don't have active reservations and are regular users
            if user.id not in users_with_active_reservations and user.role != 'admin':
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
        # Get all reservations from the past month
        one_month_ago = datetime.now() - timedelta(days=30)
        monthly_reservations = Reservedspot.query.filter(
            Reservedspot.check_in_time >= one_month_ago
        ).all()
        summary_lines = [
            f"User: {r.user.name}, Spot: {r.spot.spot_name}, Vehicle: {r.vehicle_number}, Check-in: {r.check_in_time}, Check-out: {r.check_out_time}, Cost: {r.parking_cost}, Status: {'Active' if r.active else 'Completed'}"
            for r in monthly_reservations
        ]
        email_content = "Monthly Parking Reservations Summary:\n\n" + "\n".join(summary_lines)
        send_mail(
            to="admin@parkingapp.com",
            sub="Monthly Parking Reservations Summary",
            message=email_content
        )
        return "Monthly summary has been sent to the admin!"
 
@celery.task
def export_parking_data(lot_id):
    with flask_app.app_context():
        parking_lot = Parkinglot.query.filter_by(id=lot_id).first()
        if not parking_lot:
            return "Parking lot not found!"
        csv_file_name = f'{parking_lot.landmark.replace(" ", "_")}_parking_data.csv'
        try:
            with open(csv_file_name, 'w') as file:
                file.write("Spot Name,User Name,Vehicle Number,Check In Time,Check Out Time,Parking Cost,Status\n")
                for spot in parking_lot.spots:
                    for reservation in spot.reservations:
                        check_in = reservation.check_in_time.strftime('%d-%m-%Y %H:%M') if reservation.check_in_time else "N/A"
                        check_out = reservation.check_out_time.strftime('%d-%m-%Y %H:%M') if reservation.check_out_time else "N/A"
                        status = "Active" if reservation.active else "Completed"
                        file.write(f"{spot.spot_name},{reservation.user.name},{reservation.vehicle_number},{check_in},{check_out},{reservation.parking_cost},{status}\n")
            email_body = f"Parking data for {parking_lot.landmark} has been exported. Please find the attached CSV file."
            send_mail(
                to="admin@parkingapp.com",
                sub=f"Exported Data for {parking_lot.landmark}",
                message=email_body,
                file=csv_file_name
            )
        except Exception as error:
            return str(error)
        finally:
            if os.path.exists(csv_file_name):
                os.remove(csv_file_name)
        return "Parking data export and email have been successfully completed!"
