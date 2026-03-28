from flask import Flask, request, jsonify, render_template
from flask_bcrypt import Bcrypt
import jwt
import datetime
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'

bcrypt = Bcrypt(app)

# -------------------------------
# 🌐 Frontend Page Routes
# -------------------------------
@app.route('/')
def home():
    return render_template('login.html')

@app.route('/otp-page')
def otp_page():
    return render_template('otp.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# Dummy database
users = {}
otp_store = {}

# -------------------------------
# 🔐 Register User (Secure)
# -------------------------------
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data['username']
    password = data['password']

    hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
    users[username] = {
        "password": hashed_pw,
        "balance": 5000
    }

    return jsonify({"message": "User registered securely!"})

# -------------------------------
# 🔑 Login + OTP
# -------------------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json() or request.form
    username = data['username']

    if username not in users:
        return jsonify({"error": "User not found"}), 404

    # Generate OTP
    otp = str(random.randint(100000, 999999))
    otp_store[username] = otp

    print("OTP:", otp)  # For testing

    return jsonify({"message": "OTP sent"})

# -------------------------------
# ✅ Verify OTP + JWT Token
# -------------------------------
@app.route('/verify-otp', methods=['POST'])
def verify_otp():
    data = request.json
    username = data['username']
    otp = data['otp']

    if otp_store.get(username) == otp:
        token = jwt.encode({
            'user': username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
        }, app.config['SECRET_KEY'], algorithm="HS256")

        return jsonify({"token": token})

    return jsonify({"error": "Invalid OTP"}), 401

# -------------------------------
# 💸 Fraud Detection Function
# -------------------------------
def is_suspicious(amount):
    if amount > 10000:
        return True
    return False

# -------------------------------
# 💰 Secure Transaction
# -------------------------------
@app.route('/transfer', methods=['POST'])
def transfer():
    token = request.headers.get('Authorization')

    try:
        data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        username = data['user']
    except:
        return jsonify({"error": "Invalid or expired token"}), 403

    req = request.json
    amount = req['amount']

    # Fraud detection
    if is_suspicious(amount):
        return jsonify({"warning": "Suspicious transaction blocked!"})

    users[username]['balance'] -= amount

    return jsonify({
        "message": "Transaction successful",
        "remaining_balance": users[username]['balance']
    })

    print("OTP:", otp)

# -------------------------------
# 🚫 Rate Limiting (basic)
# -------------------------------
login_attempts = {}

@app.before_request
def limit_login():
    ip = request.remote_addr

    if ip not in login_attempts:
        login_attempts[ip] = 0

    if login_attempts[ip] > 10:
        return jsonify({"error": "Too many requests"}), 429

    login_attempts[ip] += 1

# -------------------------------
if __name__ == '__main__':
    app.run()