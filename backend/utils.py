from datetime import datetime
from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity
from models import db, User


# decorator to protect routes by role
# use like: @role_required("admin")  or  @role_required("admin", "staff")
def role_required(*roles):
    def decorator(fn):
        @wraps(fn)  # wraps se flask ko original function ka naam milta hai, warna route error aata hai
        def wrapper(*args, **kwargs):
            # pehle check token hai ya nahi, nahi hai toh 401 khud de dega
            verify_jwt_in_request()

            # role humne login time pe token ke andar daala tha
            claims = get_jwt()
            if claims.get("role") not in roles:
                return {"message": "you are not allowed to access this"}, 403

            # agar admin ne beech me block kar diya toh purana token bhi kaam na kare
            user = db.session.get(User, int(get_jwt_identity()))
            if not user or not user.is_active:
                return {"message": "your account is blocked"}, 403

            return fn(*args, **kwargs)

        return wrapper

    return decorator


# small helper so i dont write int(get_jwt_identity()) everywhere
def current_user_id():
    return int(get_jwt_identity())


# trek complete hua toh uske saare booked log bhi complete ho jayenge
# admin and staff dono yahi use karte hai
def mark_trek_completed(trek):
    trek.status = "completed"
    for b in trek.bookings:
        if b.status == "booked":
            b.status = "completed"
            b.completed_on = datetime.now()
