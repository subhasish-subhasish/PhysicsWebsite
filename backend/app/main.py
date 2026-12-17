from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db import Base, engine, SessionLocal
from app.seed import seed_questions
from app.models import User
from app.security import hash_password
from app.api import health, questions, tests, calculator, reference, auth, admin, dashboard


if settings.app_env == "development":
    Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    if settings.app_env == "development":
        seed_questions(db)
    # Bootstrap admin only when explicitly configured. Never ship default credentials.
    if settings.bootstrap_admin_email and settings.bootstrap_admin_password:
        existing = db.query(User).filter(User.email == settings.bootstrap_admin_email.lower()).first()
        if not existing:
            db.add(User(email=settings.bootstrap_admin_email.lower(), full_name="PhysicsLab Administrator",
                        password_hash=hash_password(settings.bootstrap_admin_password),
                        role="admin", education_level="all", is_active=True, email_verified=True))
            db.commit()

app = FastAPI(title="PhysicsLab API", version="2.0.0",
              description="Multi-level physics learning and assessment platform")
origins = [x.strip() for x in settings.cors_origins.split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True,
                   allow_methods=["GET", "POST", "PATCH", "DELETE"], allow_headers=["Authorization", "Content-Type"])
for router in (health.router, questions.router, tests.router, calculator.router,
               reference.router, auth.router, admin.router, dashboard.router):
    app.include_router(router, prefix="/api")
