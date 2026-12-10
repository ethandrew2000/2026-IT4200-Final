import app as app_module


def test_health_returns_ok_without_pokemon_data(client):
    app_module.POKEMON.clear()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.is_json
    assert response.get_json() == {"status": "ok"}


def test_home_returns_welcome_message(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.is_json
    assert response.get_json()["message"] == "Welcome to the IT4200 Pokemon API!"


def test_home_lists_endpoints(client):
    endpoints = client.get("/").get_json()["endpoints"]
    assert "/pokemon" in endpoints
    assert "/types" in endpoints
    assert "/battle" in endpoints
    assert "/health" in endpoints
    assert "/" not in endpoints


def test_home_has_no_duplicate_endpoints(client):
    endpoints = client.get("/").get_json()["endpoints"]
    assert len(endpoints) == len(set(endpoints))
