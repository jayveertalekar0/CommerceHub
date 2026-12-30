from app.models.enums import UserRoles
from app.models.user import User


def register_test_user(client,username,email,password):
    return client.post(
        "/users/create",
        json={
            "username": username,
            "email": email,
            "password": password
        }
    )


def test_user_login(client):
    register_test_user(
        client,
        username="testlogin",
        email="test@gmail.com",
        password="test123"
    )

    response = client.post(
        "/user/login",
        data={
            "username": "test@gmail.com",
            "password": "test123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_invalid_user_login(client):

    register_test_user(
        client,
        username="invaliduser",
        email="invalid@gmail.com",
        password="test123"
    )

    response = client.post(
        "/user/login",
        data={
            "username": "invalid@gmail.com",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


def test_get_current_user(client):
    register_test_user(
        client,
        username="profileuser",
        email="profile@gmail.com",
        password="test123"
    )

    login_response = client.post(
        "/user/login",
        data={
            "username": "profile@gmail.com",
            "password": "test123"
        }
    )

    response = client.get(
        "/user/me",
        headers={"Authorization": "Bearer invalid token"}
    )

    assert response.status_code == 401

    assert response.json()["detail"] == "Invalid token"



def test_get_user_by_id(client):
    register_response = register_test_user(
        client,
        username="ownuser",
        email="own@gmail.com",
        password="test123"
    )
    id = register_response.json()["id"]
    login_response = client.post(
        "/user/login",
        data={
            "username": "own@gmail.com",
            "password": "test123"
        }
    )
    token = login_response.json()["access_token"]

    request = client.get(
        url=f"/users/{id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert request.status_code == 200
    assert request.json()["username"] == "ownuser"
    assert request.json()["email"] == "own@gmail.com"
    assert "password_hash" not in request.json()


def test_authorization_and_ownership(client):
    register_response1 = register_test_user(
        client,
        username="userA",
        email="A@gmail.com",
        password="test123"
    )
    id_A = register_response1.json()["id"]

    register_response2 = register_test_user(
        client,
        username="userB",
        email="B@gmail.com",
        password="test123"
    )

    id_B = register_response2.json()["id"]


    login_response = client.post(
        "/user/login",
        data={
            "username": "A@gmail.com",
            "password": "test123"
        }
    )
    token = login_response.json()["access_token"]

    get_request = client.get(
        url=f"/users/{id_B}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert get_request.status_code == 403
    assert get_request.json()["detail"] == "You are not authorized to perform this action"


def test_email_update_01(client):
    register_response = register_test_user(
        client,
        username="userB",
        email="B@gmail.com",
        password="test123"
    )

    id = register_response.json()["id"]

    login_response = client.post(
        "/user/login",
        data={
            "username": "B@gmail.com",
            "password": "test123"
        }
    )
    token = login_response.json()["access_token"]

    put_request = client.put(
        url=f"/users/{id}",
        params={
            "email":"new@gmail.com"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert put_request.status_code == 200
    assert put_request.json()["email"] == "new@gmail.com"


def test_email_update_02(client):
    register_response1 = register_test_user(
        client,
        username="userA",
        email="A@gmail.com",
        password="test123"
    )
    id_A = register_response1.json()["id"]

    register_response2 = register_test_user(
        client,
        username="userB",
        email="B@gmail.com",
        password="test123"
    )

    id_B = register_response2.json()["id"]

    login_response = client.post(
        "/user/login",
        data={
            "username": "A@gmail.com",
            "password": "test123"
        }
    )
    token = login_response.json()["access_token"]

    put_request = client.put(
        url=f"/users/{id_B}",
        params={
            "email" : "unauthorized@gmail.com",
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert put_request.status_code == 403
    assert put_request.json()["detail"] == "You are not authorized to perform this action"


def test_get_non_existing_user(client):
    register_test_user(
        client,
        username="userA",
        email="a@gmail.com",
        password="test123"
    )

    login_response = client.post(
        "/user/login",
        data={
            "username": "a@gmail.com",
            "password": "test123"
        }
    )

    token = login_response.json()["access_token"]

    get_request = client.get(
        url="/users/9999",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert get_request.status_code == 404
    assert get_request.json()["detail"] == "User not found"


def test_delete_own_account(client):
    register_response = register_test_user(
        client,
        username="userA",
        email="a@gmail.com",
        password="test123"
    )

    id = register_response.json()["id"]

    login_response = client.post(
        "/user/login",
        data={
            "username": "a@gmail.com",
            "password": "test123"
        }
    )

    token = login_response.json()["access_token"]

    delete_request = client.delete(
        url=f"/users/{id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert delete_request.status_code == 200
    assert delete_request.json()["status"] == "user deleted"


def test_delete_others_account(client):

    register_response1 = register_test_user(
        client,
        username="userB",
        email="b@gmail.com",
        password="test123"
    )

    idB = register_response1.json()["id"]

    register_response2 = register_test_user(
        client,
        username="userA",
        email="a@gmail.com",
        password="test123"
    )

    idA = register_response2.json()["id"]

    login_response = client.post(
        "/user/login",
        data={
            "username": "b@gmail.com",
            "password": "test123"
        }
    )

    token = login_response.json()["access_token"]

    delete_request = client.delete(
        url=f"/users/{idA}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert delete_request.status_code == 403
    assert delete_request.json()["detail"] == "You are not authorized to perform this action"


def test_get_all_users_01(client):
    register_test_user(
        client,
        username="userA",
        email="a@gmail.com",
        password="test123"
    )

    login_response = client.post(
        "/user/login",
        data={
            "username": "a@gmail.com",
            "password": "test123"
        }
    )

    token = login_response.json()["access_token"]

    get_users = client.get(
        "/users",
        params={
            "page": 1,
            "limit": 10
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert get_users.status_code == 403
    assert get_users.json()["detail"] == "Forbidden"


def test_get_all_users_02(client,db_session):
    register_test_user(
        client,
        username="user1",
        email="admin@gmail.com",
        password="test123"
    )

    user = db_session.query(User).filter(User.email=="admin@gmail.com").first()

    user.role = UserRoles.ADMIN

    db_session.commit()

    login_response = client.post(
        "/user/login",
        data={
            "username": "admin@gmail.com",
            "password": "test123"
        }
    )

    token = login_response.json()["access_token"]

    get_users = client.get(
        "/users",
        params={
            "page": 1,
            "limit": 10
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert get_users.status_code == 200
    assert "admin@gmail.com" in get_users.json()[0]["email"]


def test_invalid_pagination_parameters(client,db_session):
    register_test_user(
        client,
        username="user1",
        email="admin@gmail.com",
        password="test123"
    )

    user = db_session.query(User).filter(User.email=="admin@gmail.com").first()

    user.role = UserRoles.ADMIN

    db_session.commit()

    login_response = client.post(
        "/user/login",
        data={
            "username": "admin@gmail.com",
            "password": "test123"
        }
    )

    token = login_response.json()["access_token"]

    get_users = client.get(
        "/users",
        params={
            "page": 0,
            "limit": 101
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert get_users.status_code == 422

