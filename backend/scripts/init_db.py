import asyncio
import sys

from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings
from app.infrastructure.database.base import Base
from app.infrastructure.models import application_model, pipeline_model, run_model  # noqa: F401


async def init_db():
    db_url = settings.database_url

    if not db_url.startswith("postgresql://"):
        print("✗ Invalid DATABASE_URL format. Must start with 'postgresql://'")
        print(f"  Current URL: {db_url}")
        sys.exit(1)

    try:
        if "@" in db_url:
            parts = db_url.split("@")
            auth_part = parts[0].replace("postgresql://", "")
            user = auth_part.split(":")[0] if ":" in auth_part else auth_part
            connection_part = parts[1]
            if "/" in connection_part:
                host_port = connection_part.split("/")[0]
                database = connection_part.split("/")[1]
            else:
                host_port = connection_part
                database = "unknown"
            print(f"Connecting to database '{database}' on {host_port} as user '{user}'")
        else:
            print(f"Connecting to database: {db_url}")
    except Exception:
        print(f"Connecting to database: {db_url}")

    async_database_url = db_url.replace("postgresql://", "postgresql+asyncpg://")

    try:
        engine = create_async_engine(async_database_url, echo=False)

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        print("✓ Database tables created successfully!")
        await engine.dispose()
    except Exception as e:
        error_msg = str(e)
        print(f"\n✗ Error connecting to database: {error_msg}")
        print(f"\nDatabase URL: {db_url}")

        if (
            ("name resolution" in error_msg.lower() or "temporary failure" in error_msg.lower())
            and "postgres" in db_url
            and "@postgres:" in db_url
        ):
            print(
                "\n⚠️  You're trying to connect to 'postgres' (Docker service name) from outside Docker."
            )
            print("   This will only work if you're running inside a Docker container.")
            print("\n   Solutions:")
            print("   1. Run inside Docker:")
            print("      docker-compose exec backend python -m scripts.init_db")
            print("\n   2. Or update .env for local execution:")
            print("      DATABASE_URL=postgresql://loanuser:loanpass@localhost:5432/loandb")
            print("      (Make sure PostgreSQL is running locally on port 5432)")

        if "does not exist" in error_msg.lower():
            print(
                "\n⚠️  The database doesn't exist. PostgreSQL requires the database to be created first."
            )
            print("\n   To create the database:")
            if "localhost" in db_url or "127.0.0.1" in db_url:
                print("   psql -U postgres -c 'CREATE DATABASE loandb;'")
                print("   psql -U postgres -c \"CREATE USER loanuser WITH PASSWORD 'loanpass';\"")
                print(
                    "   psql -U postgres -c 'GRANT ALL PRIVILEGES ON DATABASE loandb TO loanuser;'"
                )
            else:
                print("   Connect to PostgreSQL and run:")
                print("   CREATE DATABASE loandb;")
                print("   CREATE USER loanuser WITH PASSWORD 'loanpass';")
                print("   GRANT ALL PRIVILEGES ON DATABASE loandb TO loanuser;")

        print("\nGeneral troubleshooting:")
        print("  1. Is PostgreSQL running?")
        print("  2. Does the database exist? (PostgreSQL requires the database to exist)")
        print("  3. Is the DATABASE_URL in .env correct?")
        print("  4. If using Docker, is the postgres service running?")
        print("     docker-compose ps postgres")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(init_db())
