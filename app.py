import os
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app: Flask = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "instance", "database.db")
db = SQLAlchemy(app)


class UserModel(db.Model):
    user_id = db.Column(db.Integer, primary_key=True)
    user_name = db.Column(db.String(80), unique=True)
    user_email = db.Column(db.String(80), unique=True)
    user_password = db.Column(db.String(255), nullable=False)
    
    def __repr__(self) -> str:
        return f"User(name = {self.user_name}, email = {self.user_email})"


@app.route("/")
def home():
    return "<h1>Function Based Flask API<h1>"


def required_error_msg(data: dict):
    """Validate incoming request data"""
    
    if not data.get("user_name"):
        return jsonify({"message": "Name is required"}), 400
    
    if not data.get("user_email"):
        return jsonify({"message": "Email is required"}), 400
    
    if not data.get("user_password"):
        return jsonify({"message": "Password is required"}), 400


@app.route("/api/users", methods=["GET"])
def get_users():
    users = UserModel.query.all()
    
    result = []
    for user in users:
        result.append({
            "user_id": user.user_id,
            "user_name": user.user_name,
            "user_email": user.user_email,
        })
    
    return jsonify(result), 200

@app.route("/api/users/<int:user_id>", methods=["GET"]) # type: ignore
def get_user(user_id):
    user = db.session.get(UserModel, user_id)
    
    if not user:
        return jsonify({"message": "User not found"}), 404
    
    return jsonify({
        "user_id": user.user_id,
        "user_name": user.user_name,
        "user_email": user.user_email
        }), 200


@app.route("/api/users/<int:user_id>", methods=["PATCH"])
def update_user(user_id):
    data = request.get_json() or {}
    user = db.session.get(UserModel, user_id)
    
    if not user:
        return jsonify({"message": "User not found"}), 404
    
    if "user_name" in data:
        user.user_name = data["user_name"]
    
    if "user_email" in data:
        user.user_email = data["user_email"]
    
    db.session.commit()
    
    return jsonify({
        "user_id": user.user_id,
        "user_name": user.user_name,
        "user_email": user.user_email}), 200


@app.route("/api/users/<int:user_id>", methods=["DELETE"]) # type: ignore
def delete_user(user_id):
    user = db.session.get(UserModel, user_id)
    
    if not user:
        return jsonify({"message": "User not found"}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({"message": "User deleted"}), 200


@app.route("/api/register", methods=["POST"]) # type: ignore
def register():
    data = request.get_json() or {}
    error = required_error_msg(data)
    
    if error:
        return error
    
    if UserModel.query.filter_by(user_email=data.get("user_email")).first():
        return jsonify({"message": "User already exists"})
    
    hashed_password = generate_password_hash(data["user_password"])
    
    user = UserModel(
        user_name=data["user_name"], # type: ignore
        user_email=data["user_email"], # type: ignore
        user_password=hashed_password) # type: ignore
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({"message": "User is sucessfully created",
                    "user": {"user_id": user.user_id,
                             "user_name": user.user_name,
                             "user_email": user.user_email}}), 201


@app.route("/api/login", methods=["POST"])  # type: ignore
def login():
    data = request.get_json() or {}
    error = required_error_msg(data=data)
    
    if error:
        return error
    
    user = UserModel.query.filter_by(user_email=data["user_email"]).first()
    
    if not user or not check_password_hash(user.user_password, data["user_password"]):
        return jsonify({"message": "Invalid credentials"}), 401
    
    return jsonify({"message": f"Welcome {user.user_name}"})


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)