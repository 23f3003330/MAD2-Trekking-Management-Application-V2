from datetime import datetime
from flask import Blueprint, request
from werkzeug.security import generate_password_hash
from models import db, User, StaffProfile, Trek, Booking
from utils import role_required, mark_trek_completed
from cache import cache, clear_trek_cache

admin_bp = Blueprint("admin", __name__)


# dashboard + stats

@admin_bp.route("/api/admin/stats", methods=["GET"])
@role_required("admin")
@cache.cached(timeout=60, key_prefix="admin_stats")  # stats 1 min tak cache me
def admin_stats():
    counts = {
        "treks": Trek.query.count(),
        "users": User.query.filter_by(role="user").count(),
        "staff": User.query.filter_by(role="staff").count(),
        "bookings": Booking.query.count(),
    }

    # har trek ki report - kitne log book kiye, kitne complete kiye
    trek_report = []
    for trek in Trek.query.all():
        booked = 0
        completed = 0
        cancelled = 0
        for b in trek.bookings:
            if b.status == "booked":
                booked += 1
            elif b.status == "completed":
                completed += 1
            elif b.status == "cancelled":
                cancelled += 1
        trek_report.append({
            "id": trek.id,
            "name": trek.name,
            "status": trek.status,
            "booked": booked,
            "completed": completed,
            "cancelled": cancelled,
            "total": booked + completed,  # cancelled wale count nahi kiye
        })

    # sabse zyada bookings wala upar
    trek_report.sort(key=lambda t: t["total"], reverse=True)

    # kitne treks kis status me hai
    status_count = {}
    for trek in Trek.query.all():
        status_count[trek.status] = status_count.get(trek.status, 0) + 1

    return {"counts": counts, "trek_report": trek_report, "status_count": status_count}, 200


# treks

# form data check karke trek ke fields return karta hai, galat hai toh error msg
def read_trek_form(data):
    name = data.get("name", "").strip()
    location = data.get("location", "").strip()
    difficulty = data.get("difficulty", "")
    duration = data.get("duration")
    start_date = data.get("start_date", "")
    total_slots = data.get("total_slots")

    if not name or not location or not difficulty or not duration or not start_date or not total_slots:
        return None, "please fill all required fields"

    if difficulty not in ["easy", "moderate", "hard"]:
        return None, "difficulty should be easy, moderate or hard"

    try:
        duration = int(duration)
        total_slots = int(total_slots)
        price = int(data.get("price") or 0)
        # string "2026-12-20" ko date me convert
        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
    except ValueError:
        return None, "duration, slots, price should be numbers and date should be valid"

    if duration < 1 or total_slots < 1:
        return None, "duration and slots should be more than 0"

    return {
        "name": name,
        "location": location,
        "difficulty": difficulty,
        "duration": duration,
        "start_date": start_date,
        "total_slots": total_slots,
        "price": price,
        "description": data.get("description", ""),
    }, None


@admin_bp.route("/api/admin/treks", methods=["GET"])
@role_required("admin")
def get_treks():
    q = request.args.get("q", "").strip()

    # search nahi kiya toh poori list cache se de do
    if not q:
        treks = cache.get("all_treks")
        if treks is None:
            # cache me nahi mila, db se lao aur cache me daal do
            treks = [t.to_dict() for t in Trek.query.order_by(Trek.start_date).all()]
            cache.set("all_treks", treks, timeout=300)
        return {"treks": treks}, 200

    # number hai toh id se search, warna naam se
    if q.isdigit():
        query = Trek.query.filter(Trek.id == int(q))
    else:
        query = Trek.query.filter(Trek.name.ilike(f"%{q}%"))
    treks = query.order_by(Trek.start_date).all()
    return {"treks": [t.to_dict() for t in treks]}, 200


@admin_bp.route("/api/admin/treks", methods=["POST"])
@role_required("admin")
def add_trek():
    fields, error = read_trek_form(request.get_json())
    if error:
        return {"message": error}, 400

    trek = Trek(**fields)  # ** se dict ke saare fields ek saath pass ho jate hai
    trek.available_slots = trek.total_slots
    trek.status = "pending"  # staff assign hone tak pending
    db.session.add(trek)
    db.session.commit()
    clear_trek_cache()
    return {"message": "trek added", "trek": trek.to_dict()}, 201


@admin_bp.route("/api/admin/treks/<int:trek_id>", methods=["PUT"])
@role_required("admin")
def edit_trek(trek_id):
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return {"message": "trek not found"}, 404

    data = request.get_json()
    fields, error = read_trek_form(data)
    if error:
        return {"message": error}, 400

    # kitne seats already book ho chuki hai
    taken = Booking.query.filter(Booking.trek_id == trek.id, Booking.status != "cancelled").count()
    if fields["total_slots"] < taken:
        return {"message": f"{taken} slots already booked, total cant be less than that"}, 400

    for key in fields:
        setattr(trek, key, fields[key])  # trek.name = fields["name"] etc
    trek.available_slots = trek.total_slots - taken

    # admin status bhi change kar sakta hai
    status = data.get("status")
    if status == "completed" and trek.status != "completed":
        mark_trek_completed(trek)
    elif status in ["pending", "approved", "open", "closed", "ongoing", "completed"]:
        trek.status = status

    db.session.commit()
    clear_trek_cache()
    return {"message": "trek updated", "trek": trek.to_dict()}, 200


@admin_bp.route("/api/admin/treks/<int:trek_id>", methods=["DELETE"])
@role_required("admin")
def delete_trek(trek_id):
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return {"message": "trek not found"}, 404
    db.session.delete(trek)  # bookings bhi delete ho jayengi (cascade)
    db.session.commit()
    clear_trek_cache()
    return {"message": "trek deleted"}, 200


@admin_bp.route("/api/admin/treks/<int:trek_id>/assign", methods=["PUT"])
@role_required("admin")
def assign_staff(trek_id):
    trek = db.session.get(Trek, trek_id)
    if not trek:
        return {"message": "trek not found"}, 404

    staff_id = request.get_json().get("staff_id")
    staff = db.session.get(User, int(staff_id)) if staff_id else None
    if not staff or staff.role != "staff":
        return {"message": "please select a valid staff"}, 400

    trek.staff_id = staff.id
    # staff mil gaya toh trek approved
    if trek.status == "pending":
        trek.status = "approved"
    db.session.commit()
    clear_trek_cache()
    return {"message": f"{staff.name} assigned to {trek.name}"}, 200


# staff

def staff_dict(user):
    d = user.to_dict()
    d["experience"] = user.staff_profile.experience if user.staff_profile else 0
    d["specialization"] = user.staff_profile.specialization if user.staff_profile else ""
    d["trek_count"] = len(user.assigned_treks)
    return d


@admin_bp.route("/api/admin/staff", methods=["GET"])
@role_required("admin")
def get_staff():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role="staff")
    if q:
        if q.isdigit():
            query = query.filter(User.id == int(q))
        else:
            query = query.filter(User.name.ilike(f"%{q}%"))
    return {"staff": [staff_dict(s) for s in query.all()]}, 200


@admin_bp.route("/api/admin/staff", methods=["POST"])
@role_required("admin")
def add_staff():
    data = request.get_json()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return {"message": "name, email and password are required"}, 400
    if User.query.filter_by(email=email).first():
        return {"message": "email already exists"}, 400

    staff = User(name=name, email=email, password=generate_password_hash(password), role="staff")
    db.session.add(staff)
    db.session.commit()  # commit pehle taaki staff.id mil jaye

    profile = StaffProfile(
        user_id=staff.id,
        experience=int(data.get("experience") or 0),
        specialization=data.get("specialization", ""),
    )
    db.session.add(profile)
    db.session.commit()
    return {"message": "staff added"}, 201


@admin_bp.route("/api/admin/staff/<int:staff_id>", methods=["PUT"])
@role_required("admin")
def edit_staff(staff_id):
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != "staff":
        return {"message": "staff not found"}, 404

    data = request.get_json()
    if not data.get("name"):
        return {"message": "name is required"}, 400

    staff.name = data.get("name").strip()
    # password tabhi change karo jab naya diya ho
    if data.get("password"):
        staff.password = generate_password_hash(data.get("password"))

    if not staff.staff_profile:
        staff.staff_profile = StaffProfile(user_id=staff.id)
    staff.staff_profile.experience = int(data.get("experience") or 0)
    staff.staff_profile.specialization = data.get("specialization", "")

    db.session.commit()
    clear_trek_cache()  # trek list me staff ka naam dikhta hai
    return {"message": "staff updated"}, 200


@admin_bp.route("/api/admin/staff/<int:staff_id>", methods=["DELETE"])
@role_required("admin")
def delete_staff(staff_id):
    staff = db.session.get(User, staff_id)
    if not staff or staff.role != "staff":
        return {"message": "staff not found"}, 404

    # iske treks ab bina staff ke ho gaye, wapas pending
    for trek in staff.assigned_treks:
        trek.staff_id = None
        trek.status = "pending"

    db.session.delete(staff)
    db.session.commit()
    clear_trek_cache()
    return {"message": "staff deleted"}, 200


# users

@admin_bp.route("/api/admin/users", methods=["GET"])
@role_required("admin")
def get_users():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role="user")
    if q:
        if q.isdigit():
            query = query.filter(User.id == int(q))
        else:
            query = query.filter(User.name.ilike(f"%{q}%"))

    users = []
    for u in query.all():
        d = u.to_dict()
        d["booking_count"] = len(u.bookings)
        users.append(d)
    return {"users": users}, 200


# blacklist / unblock - users aur staff dono ke liye same route
@admin_bp.route("/api/admin/users/<int:user_id>/toggle", methods=["PUT"])
@role_required("admin")
def toggle_user(user_id):
    user = db.session.get(User, user_id)
    if not user or user.role == "admin":
        return {"message": "user not found"}, 404

    user.is_active = not user.is_active  # true hai toh false, false hai toh true
    db.session.commit()
    if user.is_active:
        return {"message": f"{user.name} is unblocked"}, 200
    return {"message": f"{user.name} is blacklisted"}, 200


# bookings

@admin_bp.route("/api/admin/bookings", methods=["GET"])
@role_required("admin")
def get_all_bookings():
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return {"bookings": [b.to_dict() for b in bookings]}, 200
