from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
from utils import current_user_id

auth_bp = Blueprint("auth", __name__)


# only trekkers can register, staff is added by admin, admin is already made
@auth_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    phone = data.get("phone", "")

    if not name or not email or not password:
        return {"message": "name, email and password are required"}, 400

    if len(password) < 4:
        return {"message": "password should be atleast 4 characters"}, 400

    if User.query.filter_by(email=email).first():
        return {"message": "email already registered"}, 400

    user = User(
        name=name,
        email=email,
        phone=phone,
        password=generate_password_hash(password),
        role="user",  # hardcoded, koi bhi register karke admin na ban jaye
    )
    db.session.add(user)
    db.session.commit()
    return {"message": "registered successfully, please login"}, 201


# login for all 3 roles
@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()

    # same msg for both cases so nobody can guess which emails exist
    if not user or not check_password_hash(user.password, password):
        return {"message": "wrong email or password"}, 401

    if not user.is_active:
        return {"message": "your account is blocked by admin"}, 403

    # identity has to be string in new jwt version, isliye str()
    # role ko token me hi daal diya taaki baar baar db check na karna pade
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})

    return {"token": token, "user": user.to_dict()}, 200


# frontend can call this to check who is logged in
@auth_bp.route("/api/me", methods=["GET"])
@jwt_required()
def me():
    user = db.session.get(User, current_user_id())
    return {"user": user.to_dict()}, 200
