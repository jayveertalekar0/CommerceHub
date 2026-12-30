from app.models.user import User


def test_01_insert_user(db_session):
    user = User(
        username="rollback_test",
        email="rollback@example.com",
        password_hash="test_hash"
    )

    db_session.add(user)
    db_session.commit()

    result = db_session.query(User).filter(User.username=="rollback_test").first()

    assert result is not None


def test_02_database_is_empty(db_session):
    from sqlalchemy import text

    result = db_session.query(User).filter(User.username=="rollback_test").first()

    assert result is None