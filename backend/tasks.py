import os
import csv
from datetime import date, datetime, timedelta
from flask import render_template
from celery_app import celery
from app import app
from models import db, User, Trek, Booking
from mail import send_mail

# csv files yaha save hongi
EXPORT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exports")


# daily job - kal jinka trek hai unko reminder mail
@celery.task(name="tasks.daily_reminder")
def daily_reminder():
    # celery alag process hai, db use karne ke liye flask ka app context chahiye
    with app.app_context():
        tomorrow = date.today() + timedelta(days=1)
        treks = Trek.query.filter(Trek.start_date == tomorrow).all()

        count = 0
        for trek in treks:
            for b in trek.bookings:
                if b.status != "booked":
                    continue
                html = f"""
                <h3>hi {b.user.name},</h3>
                <p>reminder: your trek <b>{trek.name}</b> starts tomorrow ({trek.start_date}).</p>
                <p>location: {trek.location} | duration: {trek.duration} days</p>
                <p>pack your bags and reach on time. happy trekking!</p>
                """
                send_mail(b.user.email, f"reminder: {trek.name} starts tomorrow", html)
                count += 1

        return f"{count} reminders sent"


# monthly job - last 30 days ki report admin ko
@celery.task(name="tasks.monthly_report")
def monthly_report():
    with app.app_context():
        from_date = datetime.now() - timedelta(days=30)

        # is mahine kitne log ne trek complete kiya
        completed = Booking.query.filter(Booking.status == "completed", Booking.completed_on >= from_date).all()
        participants = len(completed)

        # kitne alag alag treks complete hue
        trek_ids = []
        for b in completed:
            if b.trek_id not in trek_ids:
                trek_ids.append(b.trek_id)
        treks_conducted = len(trek_ids)

        # is mahine ki saari bookings
        bookings = Booking.query.filter(Booking.booking_date >= from_date).all()
        cancelled = 0
        trek_count = {}  # trek name -> kitni bookings
        for b in bookings:
            if b.status == "cancelled":
                cancelled += 1
                continue
            trek_count[b.trek.name] = trek_count.get(b.trek.name, 0) + 1

        # sabse zyada bookings wale top 5
        popular = sorted(trek_count.items(), key=lambda x: x[1], reverse=True)[:5]

        html = render_template(
            "monthly_report.html",
            from_date=from_date.strftime("%d %b %Y"),
            to_date=datetime.now().strftime("%d %b %Y"),
            treks_conducted=treks_conducted,
            participants=participants,
            total_bookings=len(bookings),
            cancelled=cancelled,
            popular=popular,
            new_users=User.query.filter(User.role == "user", User.created_at >= from_date).count(),
        )

        admins = User.query.filter_by(role="admin").all()
        for admin in admins:
            send_mail(admin.email, "monthly trekking report", html)

        return "report sent"


# user ne export button dabaya tab ye chalega
@celery.task(name="tasks.export_csv")
def export_csv(user_id):
    with app.app_context():
        user = db.session.get(User, user_id)

        os.makedirs(EXPORT_FOLDER, exist_ok=True)
        # file name me user id rakhi taaki download time check kar sake ki file isi ki hai
        file_name = f"history_{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
        file_path = os.path.join(EXPORT_FOLDER, file_name)

        with open(file_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["booking id", "trek", "location", "trek date", "booked on", "status", "payment", "completed on"])
            for b in user.bookings:
                writer.writerow([
                    b.id,
                    b.trek.name,
                    b.trek.location,
                    b.trek.start_date,
                    b.booking_date.strftime("%Y-%m-%d %H:%M"),
                    b.status,
                    b.payment_status,
                    b.completed_on.strftime("%Y-%m-%d") if b.completed_on else "",
                ])

        # kaam ho gaya, user ko mail bhi kar do
        html = f"<h3>hi {user.name},</h3><p>your trekking history export is ready. csv file is attached.</p>"
        send_mail(user.email, "your trek history export is ready", html, file_path)

        return file_name
