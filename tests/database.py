from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import DATABASE_URL, TEST_DATABASE_URL

if not TEST_DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured")

if TEST_DATABASE_URL == DATABASE_URL:
    raise ValueError("Test database cannot be the development database")

test_engine = create_engine(url=TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(autocommit=False,
                                   autoflush=False,
                                   bind=test_engine
                                   )