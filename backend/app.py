from flask import Flask
from models import db
from create_admin import make_admin

app = Flask(__name__)

# sqlite file will be made inside backend/instance/ folder
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trekking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "trek-secret-key"

db.init_app(app)

# tables + admin, app start hote hi ban jayenge
with app.app_context():
    db.create_all()
    make_admin()


@app.route("/")
def home():
    return {"message": "trek api is running"}


if __name__ == "__main__":
    app.run(debug=True)
