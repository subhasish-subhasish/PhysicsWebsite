import os
from app.db import Base, engine, SessionLocal
from app.models import User
from app.security import hash_password

email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
password = os.environ.get("ADMIN_PASSWORD", "")
if not email or len(password) < 12:
    raise SystemExit("Set ADMIN_EMAIL and ADMIN_PASSWORD (at least 12 characters).")
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    if db.query(User).filter(User.email == email).first():
        raise SystemExit("That account already exists; do not overwrite it.")
    db.add(User(email=email, full_name="PhysicsLab Administrator",
                password_hash=hash_password(password), role="admin",
                education_level="all", is_active=True, email_verified=True))
    db.commit()
print("Administrator created.")
