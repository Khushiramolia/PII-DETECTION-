"""
users.py — In-memory User Database
Person 2 (Security Engineer) — renamed from models.py
  Renamed to users.py to avoid collision with Person 5's models.py (spaCy NER).
  Person 1's app.py imports: from users import users_db

Passwords are bcrypt-hashed (never stored in plain text — Person 2's requirement).
Generate new hashes with: python generate_hash.py

Default credentials:
  admin   / admin
  analyst / analyst
  auditor / auditor
"""

users_db: dict[str, dict] = {
    "admin": {
        "username": "admin",
        "password": "$2b$12$b445H4t3dY4R1k0WclL90eQbDj/B3spHO0ItexNjGpjfqoWS28qVu",
        "role": "admin",
    },
    "analyst": {
        "username": "analyst",
        "password": "$2b$12$FovVU3BfIsPzjMerK6C3ROQLe8.Giv3BXReqGrwmdfkYijiOy4wSC",
        "role": "analyst",
    },
    "auditor": {
        "username": "auditor",
        "password": "$2b$12$SF7iLUzLEQG8X/98k9MhyOGQJp2IigbXjROUa1Q0HXxC6C66q0vzm",
        "role": "auditor",
    },
}
