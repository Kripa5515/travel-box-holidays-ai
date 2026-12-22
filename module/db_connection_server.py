
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, text
from langchain_community.utilities import SQLDatabase


# ==========================================
# 1. Load Environment Variables
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / "config" / ".env"

load_dotenv(ENV_PATH)


# ==========================================
# 2. Select Database Environment
# ==========================================

DB_ENV = os.getenv("DB_ENV", "local").strip().lower()

if DB_ENV not in ("local", "server"):
    raise ValueError(
        "Invalid DB_ENV. Use 'local' or 'server'."
    )


# ==========================================
# 3. Load Selected Database Credentials
# ==========================================

prefix = "LOCAL" if DB_ENV == "local" else "SERVER"

db_host = os.getenv(f"{prefix}_DB_HOST")
db_port = int(os.getenv(f"{prefix}_DB_PORT", "3306"))
db_user = os.getenv(f"{prefix}_DB_USER")
db_password = os.getenv(f"{prefix}_DB_PASSWORD")
db_name = os.getenv(f"{prefix}_DB_NAME")

if not all([db_host, db_user, db_name]):
    raise ValueError(
        f"Missing {prefix} database configuration in .env"
    )


# ==========================================
# 4. Create SQLAlchemy Database URL
# ==========================================

db_uri = URL.create(
    drivername="mysql+mysqlconnector",
    username=db_user,
    password=db_password or "",
    host=db_host,
    port=db_port,
    database=db_name
)


# ==========================================
# 5. Allowed Views
# ==========================================

ALLOWED_TABLES = [
    "vw_services",
    "vw_travel_packages"
]


# ==========================================
# 6. Initialize LangChain SQLDatabase
# ==========================================

db = SQLDatabase.from_uri(
    db_uri,
    include_tables=ALLOWED_TABLES,
    view_support=True,
    sample_rows_in_table_info=2
)


# ==========================================
# 7. Database Connection Test
# ==========================================

def test_connection():

    try:
        with db._engine.connect() as connection:

            result = connection.execute(
                text("SELECT DATABASE()")
            )

            database_name = result.scalar()

        print("Database connection successful!")
        print(f"Environment: {DB_ENV.upper()}")
        print(f"Database: {database_name}")

        return True

    except Exception as e:

        print(f"Database connection failed: {e}")

        return False


# ==========================================
# 8. Get Available Views
# ==========================================

def get_available_views():

    return db.get_usable_table_names()


# ==========================================
# 9. Get Database Schema
# ==========================================

def get_database_schema():

    return db.get_table_info()


# ==========================================
# 10. Main Test
# ==========================================

if __name__ == "__main__":

    if test_connection():

        print("\nAvailable Views:")
        print(get_available_views())

        print("\nDatabase Schema:")
        print(get_database_schema())
