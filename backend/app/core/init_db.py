"""
Database Initialization, Lightweight Schema Upgrade & Demo Account Seeder.

What: Creates all SQLAlchemy tables, adds newly introduced `users` columns if upgrading
      an older SQLite file, and ensures the Demo Account (`citizen@lexora.legal`) exists.
Why: Guarantees both fresh deployments and existing `lexora.db` files stay in sync with
     the ORM models without requiring manual migration commands.
Used by: `app/main.py` at startup, `run_lexora.bat`, `run_lexora.ps1`, or `python -m app.core.init_db`.
"""

from sqlalchemy import inspect, text
from app.core.database import Base, SessionLocal, engine
from app.core.security import get_password_hash
from app.models.user import User, UserSession  # noqa: F401
from app.models.document import (  # noqa: F401
    AnalysisResult,
    ChatMessage,
    Document,
    DocumentChunk,
    GeneratedReport,
    MissingClauseFinding,
    RiskFinding,
)


def _upgrade_users_table_if_needed() -> None:
    """Safely add new auth/account columns to an existing SQLite users table."""
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        return

    existing_cols = {col["name"] for col in inspector.get_columns("users")}
    alter_statements = []
    if "account_type" not in existing_cols:
        alter_statements.append("ALTER TABLE users ADD COLUMN account_type VARCHAR NOT NULL DEFAULT 'standard'")
    if "is_active" not in existing_cols:
        alter_statements.append("ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1")
    if "last_login_at" not in existing_cols:
        alter_statements.append("ALTER TABLE users ADD COLUMN last_login_at DATETIME")

    if alter_statements:
        with engine.begin() as conn:
            for stmt in alter_statements:
                conn.execute(text(stmt))


def seed_demo_user() -> None:
    """Ensure the Demo Account record exists in the database."""
    db = SessionLocal()
    try:
        demo_user = db.query(User).filter(User.email == "citizen@lexora.legal").first()
        if not demo_user:
            demo_user = User(
                email="citizen@lexora.legal",
                hashed_password=get_password_hash("lexora2026"),
                full_name="Citizen Evaluator",
                account_type="demo",
                is_active=True,
            )
            db.add(demo_user)
            db.commit()
        elif demo_user.account_type != "demo":
            demo_user.account_type = "demo"
            db.commit()
    finally:
        db.close()


def init_db() -> None:
    """Create all database tables, apply lightweight column upgrades, and seed demo account."""
    Base.metadata.create_all(bind=engine)
    _upgrade_users_table_if_needed()
    seed_demo_user()


if __name__ == "__main__":
    init_db()
    print("LEXORA database initialized and demo account seeded.")
