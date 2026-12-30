from tests.database import test_engine

with test_engine.connect() as connection:
    print("successfully connected to database")