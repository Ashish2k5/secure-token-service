import os
from flask import Flask, jsonify
import requests

app = Flask(__name__)

# In a real deployment these would point at the token service's actual host.
# Defaulting to localhost so this runs standalone alongside token_service.py.
TOKEN_SERVICE_URL = os.environ.get("TOKEN_SERVICE_URL", "http://127.0.0.1:5000")


@app.route("/")
def index():
    return "Client redirection demo. POST to /trigger-redirection to run the flow."


@app.route("/trigger-redirection", methods=["POST"])
def trigger_redirection():
    try:
        # Step 1: request a token from the token service
        response = requests.post(f"{TOKEN_SERVICE_URL}/generate_token", json={})
        response.raise_for_status()
        encrypted_token = response.json()["encrypted_token"]

        # Step 2: validate the token, passing along customer/employee identifiers
        body = {"CustID": "123", "EmpID": "456"}
        response = requests.post(f"{TOKEN_SERVICE_URL}/validate_token", json=body)
        response.raise_for_status()
        encrypted_payload = response.json()["encrypted_payload"]

        # Step 3: confirm validation
        response = requests.post(f"{TOKEN_SERVICE_URL}/validated", data=encrypted_payload)
        response.raise_for_status()

        return jsonify(response.json())

    except requests.exceptions.RequestException as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5001)
