import pytest


@pytest.fixture
def new_pokemon():
    return {
        "id": 54, "name": "Psyduck", "types": ["Water"],
        "hp": 50, "attack": 52, "defense": 48, "speed": 55,
    }


@pytest.mark.parametrize("body", ["42", "true", '"Pikachu"', "[]", '["id"]'])
def test_post_rejects_non_object_json(client, body):
    before = client.get("/pokemon").get_json()
    response = client.post("/pokemon", data=body, content_type="application/json")
    assert response.status_code == 400
    assert response.get_json()["error"] == "Request body must be a JSON object"
    assert client.get("/pokemon").get_json() == before


@pytest.mark.parametrize("body", ["null", "{", ""])
def test_post_rejects_null_or_malformed_json(client, body):
    before = client.get("/pokemon").get_json()
    response = client.post("/pokemon", data=body, content_type="application/json")
    assert response.status_code == 400
    assert response.get_json()["error"] == "Request body must be JSON"
    assert client.get("/pokemon").get_json() == before


@pytest.mark.parametrize("field,value", [
    ("id", 0), ("id", -1), ("id", True), ("id", 54.0),
    ("id", "54"), ("id", None), ("id", {}), ("id", []),
    ("name", ""), ("name", " \t"), ("name", None), ("name", 42), ("name", []),
    ("types", []), ("types", "Water"), ("types", None), ("types", {}),
    ("types", [""]), ("types", ["unknown"]), ("types", [True]),
    ("types", [["Water"]]), ("types", ["Water", None]),
    ("evolves_to", 0), ("evolves_to", -1), ("evolves_to", True),
    ("evolves_to", 54.0), ("evolves_to", "54"),
    ("evolves_to", []), ("evolves_to", {}),
])
def test_post_rejects_invalid_fields_without_changing_data(client, new_pokemon, field, value):
    before = client.get("/pokemon").get_json()
    new_pokemon[field] = value
    response = client.post("/pokemon", json=new_pokemon)
    assert response.status_code == 400
    data = response.get_json()
    assert data["error"] == "Invalid Pokemon data"
    assert field in data["details"]
    assert isinstance(data["details"][field], str) and data["details"][field]
    assert client.get("/pokemon").get_json() == before


@pytest.mark.parametrize("field", ["hp", "attack", "defense", "speed"])
@pytest.mark.parametrize("value", [-1, "50", 1.5, True, None, [], {}])
def test_post_rejects_invalid_stats(client, new_pokemon, field, value):
    before = client.get("/pokemon").get_json()
    new_pokemon[field] = value
    response = client.post("/pokemon", json=new_pokemon)
    assert response.status_code == 400
    assert response.get_json()["details"][field] == "Must be a nonnegative integer"
    assert client.get("/pokemon").get_json() == before


def test_post_reports_multiple_invalid_fields(client, new_pokemon):
    new_pokemon.update(id=False, name="", types=[], hp=-1)
    response = client.post("/pokemon", json=new_pokemon)
    assert response.status_code == 400
    assert set(response.get_json()["details"]) == {"id", "name", "types", "hp"}


def test_post_normalizes_strings_and_accepts_zero_stats(client, new_pokemon):
    new_pokemon.update(name=" Psyduck ", types=[" water ", "pSyChIc"], hp=0)
    response = client.post("/pokemon", json=new_pokemon)
    assert response.status_code == 201
    pokemon = response.get_json()
    assert pokemon == {**new_pokemon, "name": "Psyduck", "types": ["Water", "Psychic"], "evolves_to": None}
    assert client.get("/pokemon/54").get_json() == pokemon
    assert "Psyduck" in [p["name"] for p in client.get("/pokemon?type=psychic").get_json()["pokemon"]]
    assert client.get("/pokemon/54/stats").get_json()["total"] == 155
    assert client.get("/battle?first=54&second=25").status_code == 200


def test_post_accepts_known_type_absent_from_original_dataset(client, new_pokemon):
    new_pokemon["types"] = ["Steel"]
    assert client.post("/pokemon", json=new_pokemon).status_code == 201
    assert "Steel" in client.get("/types").get_json()["types"]


def test_post_duplicate_id_keeps_original_record(client, new_pokemon):
    new_pokemon["id"] = 25
    original = client.get("/pokemon/25").get_json()
    response = client.post("/pokemon", json=new_pokemon)
    assert response.status_code == 409
    assert response.get_json()["error"] == "Pokemon with id 25 already exists"
    assert client.get("/pokemon/25").get_json() == original


def test_post_accepts_existing_evolution_chain(client, new_pokemon):
    new_pokemon["evolves_to"] = 7
    assert client.post("/pokemon", json=new_pokemon).status_code == 201
    assert client.get("/pokemon/54/evolution").get_json() == {
        "id": 54, "chain": ["Psyduck", "Squirtle", "Wartortle", "Blastoise"],
    }


@pytest.mark.parametrize("target,error", [(9999, "not found"), (54, "cycle")])
def test_post_rejects_missing_and_self_referencing_evolution(client, new_pokemon, target, error):
    before = client.get("/pokemon").get_json()
    new_pokemon["evolves_to"] = target
    response = client.post("/pokemon", json=new_pokemon)
    assert response.status_code == 400
    assert response.get_json()["field"] == "evolves_to"
    assert error in response.get_json()["error"]
    assert client.get("/pokemon").get_json() == before
