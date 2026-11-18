from werkzeug.security import generate_password_hash
from models import db, User


# admin ka register page nahi hai, isliye yaha se hi bana dete hai
def make_admin():
    admin = User.query.filter_by(role="admin").first()
    if admin:
        print("admin already exists")
        return

    admin = User(
        name="admin",
        email="admin@trek.com",
        password=generate_password_hash("admin123"),
        role="admin",
    )
    db.session.add(admin)
    db.session.commit()
    print("admin created -> admin@trek.com / admin123")


# can also run directly: python create_admin.py
if __name__ == "__main__":
    from app import app

    with app.app_context():
        db.create_all()
        make_admin()
