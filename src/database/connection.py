import sqlite3
import os
from pathlib import Path

os.environ["DATABASE_NAME"] = "test_inventory.db"

database_path = Path(__file__).parent / os.getenv("DATABASE_NAME", "inventory.db")
schema_path = Path(__file__).parent / "db.sql"

# Connect to the SQLite database
def get_connection():
    dbConnection = sqlite3.connect(database_path)
    dbConnection.execute("PRAGMA foreign_keys = ON")
    return dbConnection

# Create the database tables
def initialise_database():
    dbConnection = get_connection()
    dbConnection.executescript(schema_path.read_text())
    dbConnection.commit()
    dbConnection.close()

if __name__ == "__main__":
    initialise_database()