import os
import json
import base64
import secrets
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load key/IV from environment variables instead of hardcoding secrets in source.
# See .env.example for the expected format.
KEY = os.environ.get("AES_KEY", "change-this-32-byte-secret-key!!").encode("utf-8")[:32]
IV = os.environ.get("AES_IV", "change-this-16-b").encode("utf-8")[:16]


def generate_token(length=32):
    return secrets.token_hex(length)


def encrypt_payload(plaintext):
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    padded = pad(plaintext.encode("utf-8"), AES.block_size)
    encrypted = cipher.encrypt(padded)
    return base64.b64encode(encrypted).decode("utf-8")


def decrypt_payload(ciphertext):
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    decrypted = cipher.decrypt(base64.b64decode(ciphertext))
    unpadded = unpad(decrypted, AES.block_size)
    return unpadded.decode("utf-8")


@app.route("/")
def home():
    return "Welcome to the Token Generation Service"


@app.route("/generate_token", methods=["POST"])
def generate_token_route():
    token = generate_token()
    encrypted_token = encrypt_payload(token)
    return jsonify({"token": token, "encrypted_token": encrypted_token})


@app.route("/decrypt_token", methods=["POST"])
def decrypt_token_route():
    data = request.json
    encrypted_token = data.get("encrypted_token")
    if not encrypted_token:
        return jsonify({"error": "No encrypted token provided"}), 400
    decrypted_token = decrypt_payload(encrypted_token)
    return jsonify({"decrypted_token": decrypted_token})


@app.route("/validate_token", methods=["POST"])
def validate_token_route():
    data = request.json
    cust_id = data.get("CustID")
    emp_id = data.get("EmpID")
    if not cust_id or not emp_id:
        return jsonify({"error": "Missing CustID or EmpID"}), 400

    payload = {"CustID": cust_id, "EmpID": emp_id}
    encrypted_payload = encrypt_payload(json.dumps(payload))
    return jsonify({"encrypted_payload": encrypted_payload})


@app.route("/validated", methods=["POST"])
def validate_route():
    encrypted_payload = request.get_data(as_text=True)
    if not encrypted_payload:
        return jsonify({"error": "No encrypted payload provided"}), 400
    try:
        decrypted_payload = decrypt_payload(encrypted_payload)
        payload = json.loads(decrypted_payload)
    except Exception as e:
        return jsonify({"error": "Decryption or JSON parsing failed", "details": str(e)}), 400

    cust_id = payload.get("CustID")
    emp_id = payload.get("EmpID")
    if cust_id and emp_id:
        return jsonify({"status": "Valid", "CustID": cust_id, "EmpID": emp_id})
    return jsonify({"status": "Invalid"}), 400


if __name__ == "__main__":
    app.run(debug=True)
