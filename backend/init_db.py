from app.database import DEFAULT_DB_PATH, init_db


if __name__ == "__main__":
    init_db()
    print(f"Database initialized: {DEFAULT_DB_PATH}")

