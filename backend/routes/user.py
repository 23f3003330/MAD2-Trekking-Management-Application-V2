import os
from flask import Blueprint, request, send_from_directory
from werkzeug.security import generate_password_hash
from models import db, User, Trek, Booking
from utils import role_required, current_user_id
from celery_app import celery

user_bp = Blueprint("user", __name__)


# open treks with search + filters
@user_bp.route("/api/user/treks", methods=["GET"])
@role_required("user")
def open_treks():
    q = request.args.get("q", "").strip()
    difficulty = request.args.get("difficulty", "")
    location = request.args.get("location", "").strip()
    max_days = request.args.get("max_days", "")

    # user ko sirf open treks dikhne chahiye
    query = Trek.query.filter_by(status="open")

    # jo filter diya hai wahi lagao, baaki skip
    if q:
        query = query.filter(Trek.name.ilike(f"%{q}%"))
    if difficulty:
        query = query.filter(Trek.difficulty == difficulty)
    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))
    if max_days.isdigit():
        query = query.filter(Trek.duration <= int(max_days))

    treks = query.order_by(Trek.start_date).all()

    # kaunse treks maine already book kiye hai, taaki button pe "booked" dikha sake
    my_trek_ids = []
    for b in Booking.query.filter_by(user_id=current_user_id()).all():
        if b.status != "cancelled":
            my_trek_ids.append(b.trek_id)

    result = []
    for t in treks:
        d = t.to_dict()
        d["already_booked"] = t.id in my_trek_ids
        result.append(d)
    return {"treks": result}, 200


@user_bp.route("/api/user/treks/<int:trek_id>/book", methods=["POST"])
@role_required("user")
def book_trek(trek_id):
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return {"message": "trek not found"}, 404

    # check 1 - trek open hona chahiye
    if trek.status != "open":
        return {"message": "booking is closed for this trek"}, 400

    # check 2 - same trek dobara book nahi kar sakte (cancel kiya tha toh kar sakte hai)
    old = Booking.query.filter(
        Booking.user_id == current_user_id(),
        Booking.trek_id == trek.id,
        Booking.status != "cancelled",
    ).first()
    if old:
        return {"message": "you have already booked this trek"}, 400

    # check 3 - slots bache hone chahiye
    if trek.available_slots <= 0:
        return {"message": "sorry, all slots are full"}, 400

    booking = Booking(user_id=current_user_id(), trek_id=trek.id)
    trek.available_slots -= 1  # ek seat kam
    db.session.add(booking)
    db.session.commit()
    return {"message": f"{trek.name} booked successfully"}, 201


# my bookings with booking status and trek status
@user_bp.route("/api/user/bookings", methods=["GET"])
@role_required("user")
def my_bookings():
    bookings = Booking.query.filter_by(user_id=current_user_id()).order_by(Booking.booking_date.desc()).all()
    return {"bookings": [b.to_dict() for b in bookings]}, 200


# user apni booking cancel kar sakta hai, trek start hone se pehle
@user_bp.route("/api/user/bookings/<int:booking_id>/cancel", methods=["PUT"])
@role_required("user")
def cancel_booking(booking_id):
    booking = db.session.get(Booking, booking_id)

    # dusre ki booking cancel nahi kar sakte
    if not booking or booking.user_id != current_user_id():
        return {"message": "booking not found"}, 404

    if booking.status != "booked":
        return {"message": "only booked treks can be cancelled"}, 400

    if booking.trek.status in ["ongoing", "completed"]:
        return {"message": "trek already started, cant cancel now"}, 400

    booking.status = "cancelled"
    booking.trek.available_slots += 1  # seat wapas
    db.session.commit()
    return {"message": "booking cancelled"}, 200


@user_bp.route("/api/user/profile", methods=["GET"])
@role_required("user")
def get_profile():
    user = db.session.get(User, current_user_id())
    return {"user": user.to_dict()}, 200


@user_bp.route("/api/user/profile", methods=["PUT"])
@role_required("user")
def update_profile():
    user = db.session.get(User, current_user_id())
    data = request.get_json()

    name = data.get("name", "").strip()
    if not name:
        return {"message": "name cant be empty"}, 400

    # password optional hai, diya toh hi change hoga
    password = data.get("password", "")
    if password and len(password) < 4:
        return {"message": "password should be atleast 4 characters"}, 400

    user.name = name
    if password:
        user.password = generate_password_hash(password)

    db.session.commit()
    return {"message": "profile updated", "user": user.to_dict()}, 200


# csv export - celery me task bhej do, user ko wait nahi karna padega
@user_bp.route("/api/user/export", methods=["POST"])
@role_required("user")
def start_export():
    # send_task naam se task bhejta hai, tasks.py import nahi karna pada (warna circular import hota)
    task = celery.send_task("tasks.export_csv", args=[current_user_id()])
    return {"message": "export started, we will notify you", "task_id": task.id}, 202


# frontend baar baar ye check karega ki task khatam hua ya nahi
@user_bp.route("/api/user/export/<task_id>", methods=["GET"])
@role_required("user")
def export_status(task_id):
    result = celery.AsyncResult(task_id)
    if result.state == "SUCCESS":
        return {"ready": True, "file_name": result.result}, 200
    if result.state == "FAILURE":
        return {"ready": False, "message": "export failed"}, 500
    return {"ready": False}, 200


@user_bp.route("/api/user/export/download/<file_name>", methods=["GET"])
@role_required("user")
def download_export(file_name):
    # dusre user ki file download na kar paye
    if not file_name.startswith(f"history_{current_user_id()}_"):
        return {"message": "not allowed"}, 403
    folder = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exports")
    return send_from_directory(folder, file_name, as_attachment=True)
