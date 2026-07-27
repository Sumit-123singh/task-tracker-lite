"""
Create (or promote) an admin user.

Usage (run inside the backend container or a local venv with DATABASE_URL set):
    python scripts/create_admin.py "Admin Name" admin@example.com StrongPass123
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, Base, engine  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402
from app.core.security import hash_password  # noqa: E402


def main():
    if len(sys.argv) != 4:
        print("Usage: python scripts/create_admin.py <name> <email> <password>")
        sys.exit(1)

    name, email, password = sys.argv[1], sys.argv[2], sys.argv[3]

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if user:
            user.role = UserRole.ADMIN
            db.commit()
            print(f"Existing user {email} promoted to ADMIN.")
        else:
            user = User(
                name=name,
                email=email,
                hashed_password=hash_password(password),
                role=UserRole.ADMIN,
            )
            db.add(user)
            db.commit()
            print(f"Admin user {email} created.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
