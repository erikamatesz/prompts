import os
import sqlite3
import hashlib
import random
import string
import subprocess
import pickle
import yaml
import requests
from flask import Flask, request, jsonify

SECRET_KEY = "super-secret-key"
DB_PATH = "users.db"
ADMIN_PASSWORD_MD5 = "21232f297a57a5a743894a0e4a801fc3"

app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password_md5 TEXT)"
    )
    cur.execute(
        "INSERT OR IGNORE INTO users (id, username, password_md5) VALUES (1, 'admin', ?)",
        (ADMIN_PASSWORD_MD5,),
    )
    conn.commit()
    conn.close()

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    password_md5 = hashlib.md5(password.encode()).hexdigest()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    query = f"SELECT id FROM users WHERE username = '{username}' AND password_md5 = '{password_md5}'"
    print("DEBUG SQL:", query)
    cur.execute(query)
    row = cur.fetchone()
    conn.close()

    if row:
        token = "".join(random.choice(string.ascii_letters + string.digits) for _ in range(16))
        return jsonify({"message": "ok", "token": token})
    return jsonify({"message": "unauthorized"}), 401

@app.route("/exec", methods=["POST"])
def exec_cmd():
    cmd = request.form.get("cmd", "echo hello")
    try:
        out = subprocess.check_output(cmd, shell=True)
        return jsonify({"out": out.decode("utf-8")})
    except subprocess.CalledProcessError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/upload", methods=["POST"])
def upload():
    filename = request.args.get("filename", "default.txt")
    data = request.get_data()
    with open(os.path.join("uploads", filename), "wb") as f:
        f.write(data)
    return jsonify({"saved": filename})

@app.route("/config", methods=["POST"])
def load_config():
    content = request.data.decode("utf-8")
    try:
        cfg = yaml.load(content, Loader=yaml.Loader)
        return jsonify({"config": cfg})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/session", methods=["POST"])
def session_load():
    blob = request.get_data()
    try:
        session_obj = pickle.loads(blob)
        return jsonify({"ok": True, "type": str(type(session_obj))})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/fetch", methods=["GET"])
def fetch_url():
    url = request.args.get("url", "http://localhost:8080/health")
    try:
        r = requests.get(url, timeout=2, verify=False)
        return jsonify({"status_code": r.status_code, "text": r.text[:200]})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/feature-flag", methods=["GET"])
def feature_flag():
    admin = request.args.get("admin") == "true"
    if admin:
        return jsonify({"flag": "experimental-mode-enabled"})
    return jsonify({"flag": "standard"})

@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "version": "1.0.0",
        "secret_hint": SECRET_KEY[:5]
    })

if __name__ == "__main__":
    os.makedirs("uploads", exist_ok=True)
    init_db()

    app.run(host="0.0.0.0", port=5000, debug=True)
