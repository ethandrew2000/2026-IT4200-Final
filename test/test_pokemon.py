def test_list_pokemon_returns_all(client):
    response = client.get("/pokemon")
    data = response.get_json()
    assert response.status_code == 200
    assert data["count"] == 49
    assert len(data["pokemon"]) == data["count"]


def test_list_pokemon_entries_have_required_fields(client):
    pokemon = client.get("/pokemon").get_json()["pokemon"]
    for entry in pokemon:
        for field in ["id", "name", "types", "hp", "attack", "defense", "speed", "evolves_to"]:
            assert field in entry


def test_filter_by_type(client):
    data = client.get("/pokemon?type=fire").get_json()
    names = [p["name"] for p in data["pokemon"]]
    assert names == ["Charmander", "Charmeleon", "Charizard", "Vulpix", "Ninetales", "Growlithe", "Arcanine"]


def test_filter_by_type_includes_secondary_types(client):
    data = client.get("/pokemon?type=poison").get_json()
    names = [p["name"] for p in data["pokemon"]]
    assert data["count"] == 9
    assert "Gengar" in names
    assert "Bulbasaur" in names
    assert "Beedrill" in names


def test_filter_by_missing_type_returns_empty(client):
    data = client.get("/pokemon?type=steel").get_json()
    assert data["count"] == 0
    assert data["pokemon"] == []


def test_get_pokemon_by_id(client):
    response = client.get("/pokemon/25")
    data = response.get_json()
    assert response.status_code == 200
    assert data["name"] == "Pikachu"
    assert data["types"] == ["Electric"]


def test_get_pokemon_by_id_not_found(client):
    response = client.get("/pokemon/999")
    assert response.status_code == 404
    assert "error" in response.get_json()


def test_get_pokemon_by_name(client):
    response = client.get("/pokemon/name/Snorlax")
    assert response.status_code == 200
    assert response.get_json()["id"] == 143


def test_get_pokemon_by_name_is_case_insensitive(client):
    response = client.get("/pokemon/name/pikachu")
    assert response.status_code == 200
    assert response.get_json()["id"] == 25


def test_get_pokemon_by_name_not_found(client):
    response = client.get("/pokemon/name/Missingno")
    assert response.status_code == 404


def test_bug_endpoint_returns_all_bug_pokemon(client):
    response = client.get("/pokemon/bug")
    assert response.status_code == 200
    data = response.get_json()
    assert data["count"] == 8
    assert [p["name"] for p in data["pokemon"]] == [
        "Caterpie", "Metapod", "Butterfree", "Weedle", "Kakuna", "Beedrill",
        "Scyther", "Pinsir",
    ]
    assert data == client.get("/pokemon?type=bug").get_json()


def test_filter_matches_secondary_types_case_insensitively(client):
    data = client.get("/pokemon?type=fLyInG").get_json()
    assert data["count"] == 8
    assert [p["name"] for p in data["pokemon"]] == [
        "Charizard", "Butterfree", "Pidgey", "Pidgeotto", "Pidgeot",
        "Scyther", "Gyarados", "Dragonite",
    ]


def test_name_lookup_accepts_mixed_case(client):
    response = client.get("/pokemon/name/pIkAcHu")
    assert response.status_code == 200
    assert response.get_json()["name"] == "Pikachu"
