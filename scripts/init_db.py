import asyncio
from app.db.database import engine, Base
from app.db import models  # noqa: F401  (register models)

async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Database tables created")

if __name__ == "__main__":
    asyncio.run(main())