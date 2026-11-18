from datetime import timedelta
from flask import Flask
from flask_jwt_extended import JWTManager
from models import db
from cache import cache
from create_admin import make_admin
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.staff import staff_bp
from routes.user import user_bp

app = Flask(__name__)

# sqlite file will be made inside backend/instance/ folder
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trekking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "trek-secret-key"

# jwt settings
app.config["JWT_SECRET_KEY"] = "trek-jwt-secret-key-for-mad2-project-2026"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=24)  # 1 din tak login rahega

# redis cache settings, db 2 use kiya (0 aur 1 celery use kar raha hai)
app.config["CACHE_TYPE"] = "RedisCache"
app.config["CACHE_REDIS_URL"] = "redis://localhost:6379/2"
app.config["CACHE_DEFAULT_TIMEOUT"] = 300  # 5 min baad cache apne aap expire

db.init_app(app)
jwt = JWTManager(app)
cache.init_app(app)

# all routes are in routes/ folder as blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(staff_bp)
app.register_blueprint(user_bp)

# tables + admin, app start hote hi ban jayenge
with app.app_context():
    db.create_all()
    make_admin()


@app.route("/")
def home():
    return {"message": "trek api is running"}


if __name__ == "__main__":
    app.run(debug=True)
