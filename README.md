# Secure Token Service

A small demo of a token generation, AES encryption, and validation flow between two Flask services — the kind of pattern used when one internal service needs to hand off an authenticated redirect to another.

## What it does

- **`token_service.py`** — generates a random token, encrypts it with AES-256-CBC, and exposes endpoints to encrypt/decrypt/validate payloads
- **`client_demo.py`** — simulates a client requesting a token, validating it with a customer/employee ID payload, and confirming the validation — demonstrating the full round trip between two services

## Flow

1. Client requests a token from the token service (`/generate_token`)
2. Client sends a `CustID`/`EmpID` payload to be encrypted and validated (`/validate_token`)
3. Client posts the encrypted payload back for final confirmation (`/validated`)

## Tech stack

- Python, Flask
- PyCryptodome (AES-256-CBC encryption)
- Requests

## How to run

```bash
pip install -r requirements.txt

# Terminal 1
python token_service.py

# Terminal 2
python client_demo.py

# Terminal 3
curl -X POST http://127.0.0.1:5001/trigger-redirection
```

Expected output:
```json
{"CustID": "123", "EmpID": "456", "status": "Valid"}
```

## Security notes

- The AES key/IV are read from environment variables (`AES_KEY`, `AES_IV`), not hardcoded. Copy `.env.example` to `.env` and set your own values (or just run as-is — safe placeholder defaults are used if unset, since this is a demo, not a production credential).
- **Never commit real encryption keys to source control.** `.env` is gitignored for this reason.
