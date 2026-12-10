import pytest

import app as app_module


def test_evolution_chain_from_first_stage(client):
    data = client.get("/pokemon/4/evolution").get_json()
    assert data["chain"] == ["Charmander", "Charmeleon", "Charizard"]


def test_evolution_chain_from_middle_stage(client):
    data = client.get("/pokemon/8/evolution").get_json()
    assert data["chain"] == ["Wartortle", "Blastoise"]


def test_evolution_chain_for_final_stage(client):
    data = client.get("/pokemon/150/evolution").get_json()
    assert data["chain"] == ["Mewtwo"]


def test_evolution_not_found(client):
    assert client.get("/pokemon/999/evolution").status_code == 404


def test_stats_total(client):
    data = client.get("/pokemon/143/stats").get_json()
    assert data["name"] == "Snorlax"
    assert data["total"] == 160 + 110 + 65 + 30


def test_stats_not_found(client):
    assert client.get("/pokemon/999/stats").status_code == 404


def test_types_are_sorted_and_unique(client):
    data = client.get("/types").get_json()
    assert data["types"] == sorted(set(data["types"]))
    assert data["count"] == len(data["types"])
    assert "Poison" in data["types"]
    assert "Flying" in data["types"]


def test_random_returns_known_pokemon(client):
    ids = [p["id"] for p in client.get("/pokemon").get_json()["pokemon"]]
    data = client.get("/random").get_json()
    assert data["id"] in ids


@pytest.mark.parametrize("pokemon_id", [1, 3])
def test_evolution_returns_json_error_for_missing_reference(client, pokemon_id):
    app_module.find_by_id(pokemon_id)["evolves_to"] = 9999
    response = client.get("/pokemon/1/evolution")
    assert response.status_code == 409
    assert response.get_json() == {"error": "Evolution target with id 9999 not found"}


@pytest.mark.parametrize("links", [{1: 1}, {1: 2, 2: 1}, {1: 2, 2: 3, 3: 2}])
def test_evolution_stops_on_cycles(client, monkeypatch, links):
    for pokemon_id, target in links.items():
        app_module.find_by_id(pokemon_id)["evolves_to"] = target
    original_find = app_module.find_by_id
    calls = 0

    def bounded_find(pokemon_id):
        nonlocal calls
        calls += 1
        if calls > 5:
            pytest.fail("Evolution traversal did not stop on a cycle")
        return original_find(pokemon_id)

    monkeypatch.setattr(app_module, "find_by_id", bounded_find)
    response = client.get("/pokemon/1/evolution")
    assert response.status_code == 409
    assert response.get_json() == {"error": "Evolution chain contains a cycle"}


@pytest.mark.parametrize("links,error", [
    ({1: 9999}, "not found"),
    ({1: 1}, "cycle"),
    ({1: 2, 2: 1}, "cycle"),
    ({1: 54}, "cycle"),
])
def test_post_rejects_broken_or_cyclic_evolution_chain(client, links, error):
    for pokemon_id, target in links.items():
        app_module.find_by_id(pokemon_id)["evolves_to"] = target
    before = client.get("/pokemon").get_json()
    response = client.post("/pokemon", json={
        "id": 54, "name": "Psyduck", "types": ["Water"],
        "hp": 50, "attack": 52, "defense": 48, "speed": 55, "evolves_to": 1,
    })
    assert response.status_code == 400
    assert error in response.get_json()["error"]
    assert client.get("/pokemon").get_json() == before
