from flask import Blueprint, request
from models import db, Trek, Booking
from utils import role_required, current_user_id, mark_trek_completed
from cache import clear_trek_cache

staff_bp = Blueprint("staff", __name__)


# trek tabhi milega jab ye staff usko assigned hai, warna None
def get_my_trek(trek_id):
    trek = db.session.get(Trek, trek_id)
    if not trek or trek.staff_id != current_user_id():
        return None
    return trek


# count of people who booked (cancelled wale nahi)
def booked_count(trek):
    count = 0
    for b in trek.bookings:
        if b.status != "cancelled":
            count += 1
    return count


# dashboard - only my treks
@staff_bp.route("/api/staff/treks", methods=["GET"])
@role_required("staff")
def my_treks():
    treks = Trek.query.filter_by(staff_id=current_user_id()).order_by(Trek.start_date).all()
    result = []
    for trek in treks:
        d = trek.to_dict()
        d["trekker_count"] = booked_count(trek)
        result.append(d)
    return {"treks": result}, 200


# one trek with its participants
@staff_bp.route("/api/staff/treks/<int:trek_id>", methods=["GET"])
@role_required("staff")
def trek_detail(trek_id):
    trek = get_my_trek(trek_id)
    if not trek:
        return {"message": "this trek is not assigned to you"}, 403

    d = trek.to_dict()
    d["trekker_count"] = booked_count(trek)
    participants = []
    for b in trek.bookings:
        p = b.to_dict()
        p["user_email"] = b.user.email
        participants.append(p)
    return {"trek": d, "participants": participants}, 200


@staff_bp.route("/api/staff/treks/<int:trek_id>/slots", methods=["PUT"])
@role_required("staff")
def update_slots(trek_id):
    trek = get_my_trek(trek_id)
    if not trek:
        return {"message": "this trek is not assigned to you"}, 403

    try:
        slots = int(request.get_json().get("available_slots"))
    except (TypeError, ValueError):
        return {"message": "slots should be a number"}, 400

    # jitne log book kar chuke unki seat to rakhni padegi
    max_slots = trek.total_slots - booked_count(trek)
    if slots < 0 or slots > max_slots:
        return {"message": f"available slots should be between 0 and {max_slots}"}, 400

    trek.available_slots = slots
    db.session.commit()
    clear_trek_cache()
    return {"message": "slots updated"}, 200


@staff_bp.route("/api/staff/treks/<int:trek_id>/status", methods=["PUT"])
@role_required("staff")
def update_status(trek_id):
    trek = get_my_trek(trek_id)
    if not trek:
        return {"message": "this trek is not assigned to you"}, 403

    status = request.get_json().get("status")
    # staff yahi 4 status set kar sakta hai, pending/approved admin ka kaam hai
    if status not in ["open", "closed", "ongoing", "completed"]:
        return {"message": "invalid status"}, 400

    if trek.status == "completed":
        return {"message": "trek is already completed"}, 400

    if status == "completed":
        mark_trek_completed(trek)
    else:
        trek.status = status
    db.session.commit()
    clear_trek_cache()
    return {"message": f"trek marked as {status}"}, 200


# remove someone from participant list
@staff_bp.route("/api/staff/bookings/<int:booking_id>/remove", methods=["PUT"])
@role_required("staff")
def remove_participant(booking_id):
    booking = db.session.get(Booking, booking_id)
    # booking ka trek bhi isi staff ka hona chahiye
    if not booking or booking.trek.staff_id != current_user_id():
        return {"message": "not allowed"}, 403

    if booking.status != "booked":
        return {"message": "only booked participants can be removed"}, 400

    booking.status = "cancelled"
    booking.trek.available_slots += 1  # seat wapas khali
    db.session.commit()
    clear_trek_cache()
    return {"message": f"{booking.user.name} removed from trek"}, 200
