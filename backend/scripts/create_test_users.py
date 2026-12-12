from getpass import getpass

from app.db.session import SessionLocal
from app.db.models import Tenant, User
from app.core.security import hash_password


def create_test_user(tenant_slug: str, email: str, password: str):
    db = SessionLocal()

    try:
        tenant = db.query(Tenant).filter_by(
            slug=tenant_slug
        ).first()

        if not tenant:
            print(f"Tenant not found: {tenant_slug}")
            return

        existing_user = db.query(User).filter_by(
            tenant_id=tenant.id,
            email=email,
        ).first()

        if existing_user:
            print(f"User already exists: {email}")
            return

        user = User(
            tenant_id=tenant.id,
            email=email,
            hashed_password=hash_password(password),
        )

        db.add(user)
        db.commit()

        print(f"Created user: {email} for {tenant_slug}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    alpha_password = getpass("Enter Alpha test password: ")
    beta_password = getpass("Enter Beta test password: ")

    create_test_user(
        "tenant_alpha",
        "alpha@example.com",
        alpha_password,
    )

    create_test_user(
        "tenant_beta",
        "beta@example.com",
        beta_password,
    )