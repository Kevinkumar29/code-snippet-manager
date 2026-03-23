from app.core.database import Base, engine
from app.models.user import User
from app.models.snippet import Snippet
from app.models.refresh_token import RefreshToken


def create_tables():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")


def drop_tables():
    print("Dropping database tables...")
    Base.metadata.drop_all(bind=engine)
    print("Tables dropped successfully!")


def reset_database():
    print("Resetting database...")
    drop_tables()
    create_tables()
    print("Database reset complete!")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python migrate.py [create|drop|reset]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "create":
        create_tables()
    elif command == "drop":
        drop_tables()
    elif command == "reset":
        reset_database()
    else:
        print(f"Unknown command: {command}")
        print("Available commands: create, drop, reset")
