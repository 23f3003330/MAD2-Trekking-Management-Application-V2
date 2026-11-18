from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# user table - admin, staff and normal trekker sab yahi pe hai
# role column se pata chalega kon kya hai ("admin" / "staff" / "user")
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)  # hashed password store hoga, plain nahi
    role = db.Column(db.String(20), nullable=False, default="user")
    is_active = db.Column(db.Boolean, default=True)  # false = blacklisted
    created_at = db.Column(db.DateTime, default=datetime.now)

    # one user -> many bookings
    bookings = db.relationship("Booking", backref="user", lazy=True, cascade="all, delete")

    # only for staff: one staff -> one profile
    # uselist=False means it gives single object not a list
    staff_profile = db.relationship("StaffProfile", backref="user", uselist=False, cascade="all, delete")

    # only for staff: one staff -> many treks assigned
    assigned_treks = db.relationship("Trek", backref="staff", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.strftime("%Y-%m-%d"),
        }

    def __repr__(self):
        return f"<User {self.id} {self.email} {self.role}>"


# extra details for staff, user table me ye sab daalna messy hota
class StaffProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    experience = db.Column(db.Integer, default=0)  # in years
    specialization = db.Column(db.String(100))  # eg. high altitude, snow treks

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "experience": self.experience,
            "specialization": self.specialization,
        }


class Trek(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # easy / moderate / hard
    duration = db.Column(db.Integer, nullable=False)  # in days
    start_date = db.Column(db.Date, nullable=False)
    total_slots = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Integer, default=0)
    description = db.Column(db.Text)
    # status flow: pending -> approved -> open -> closed -> ongoing -> completed
    status = db.Column(db.String(20), default="pending")
    # kis staff ko assign hai, starting me null rahega
    staff_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

    # one trek -> many bookings, trek delete toh bookings bhi delete
    bookings = db.relationship("Booking", backref="trek", lazy=True, cascade="all, delete")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "location": self.location,
            "difficulty": self.difficulty,
            "duration": self.duration,
            "start_date": self.start_date.strftime("%Y-%m-%d"),
            "total_slots": self.total_slots,
            "available_slots": self.available_slots,
            "price": self.price,
            "description": self.description,
            "status": self.status,
            "staff_id": self.staff_id,
            "staff_name": self.staff.name if self.staff else None,
        }

    def __repr__(self):
        return f"<Trek {self.id} {self.name} {self.status}>"


# booking = connects user and trek
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("trek.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.String(20), default="booked")  # booked / cancelled / completed
    payment_status = db.Column(db.String(20), default="pending")  # pending / paid
    completed_on = db.Column(db.DateTime, nullable=True)  # trek complete hone ki date

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.name,
            "trek_id": self.trek_id,
            "trek_name": self.trek.name,
            "trek_status": self.trek.status,
            "start_date": self.trek.start_date.strftime("%Y-%m-%d"),
            "booking_date": self.booking_date.strftime("%Y-%m-%d %H:%M"),
            "status": self.status,
            "payment_status": self.payment_status,
            "completed_on": self.completed_on.strftime("%Y-%m-%d") if self.completed_on else None,
        }

    def __repr__(self):
        return f"<Booking {self.id} user={self.user_id} trek={self.trek_id} {self.status}>"
