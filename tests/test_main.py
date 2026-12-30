


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {"status": "Commerce Hub backend is running"}


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {"message": "welcome to the Commerce Hub backend"}


def test_database_connection(client):
    response = client.get("/db-check")

    assert response.status_code == 200
    assert response.json()["name"] == "commercehub_test"

