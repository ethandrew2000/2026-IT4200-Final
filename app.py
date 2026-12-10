from flask import Flask, jsonify, request
import random

from areas import AREAS

app = Flask(__name__)

TYPE_NAMES = {
    name.lower(): name for name in (
        "Normal", "Fire", "Water", "Electric", "Grass", "Ice", "Fighting",
        "Poison", "Ground", "Flying", "Psychic", "Bug", "Rock", "Ghost",
        "Dragon", "Dark", "Steel", "Fairy",
    )
}

POKEMON = [
    {"id": 1, "name": "Bulbasaur", "types": ["Grass", "Poison"], "hp": 45, "attack": 49, "defense": 49, "speed": 45, "evolves_to": 2},
    {"id": 2, "name": "Ivysaur", "types": ["Grass", "Poison"], "hp": 60, "attack": 62, "defense": 63, "speed": 60, "evolves_to": 3},
    {"id": 3, "name": "Venusaur", "types": ["Grass", "Poison"], "hp": 80, "attack": 82, "defense": 83, "speed": 80, "evolves_to": None},
    {"id": 4, "name": "Charmander", "types": ["Fire"], "hp": 39, "attack": 52, "defense": 43, "speed": 65, "evolves_to": 5},
    {"id": 5, "name": "Charmeleon", "types": ["Fire"], "hp": 58, "attack": 64, "defense": 58, "speed": 80, "evolves_to": 6},
    {"id": 6, "name": "Charizard", "types": ["Fire", "Flying"], "hp": 78, "attack": 84, "defense": 78, "speed": 100, "evolves_to": None},
    {"id": 7, "name": "Squirtle", "types": ["Water"], "hp": 44, "attack": 48, "defense": 65, "speed": 43, "evolves_to": 8},
    {"id": 8, "name": "Wartortle", "types": ["Water"], "hp": 59, "attack": 63, "defense": 80, "speed": 58, "evolves_to": 9},
    {"id": 9, "name": "Blastoise", "types": ["Water"], "hp": 79, "attack": 83, "defense": 100, "speed": 78, "evolves_to": None},
    {"id": 10, "name": "Caterpie", "types": ["Bug"], "hp": 45, "attack": 30, "defense": 35, "speed": 45, "evolves_to": 11},
    {"id": 11, "name": "Metapod", "types": ["Bug"], "hp": 50, "attack": 20, "defense": 55, "speed": 30, "evolves_to": 12},
    {"id": 12, "name": "Butterfree", "types": ["Bug", "Flying"], "hp": 60, "attack": 45, "defense": 50, "speed": 70, "evolves_to": None},
    {"id": 13, "name": "Weedle", "types": ["Bug", "Poison"], "hp": 40, "attack": 35, "defense": 30, "speed": 50, "evolves_to": 14},
    {"id": 14, "name": "Kakuna", "types": ["Bug", "Poison"], "hp": 45, "attack": 25, "defense": 50, "speed": 35, "evolves_to": 15},
    {"id": 15, "name": "Beedrill", "types": ["Bug", "Poison"], "hp": 65, "attack": 90, "defense": 40, "speed": 75, "evolves_to": None},
    {"id": 16, "name": "Pidgey", "types": ["Normal", "Flying"], "hp": 40, "attack": 45, "defense": 40, "speed": 56, "evolves_to": 17},
    {"id": 17, "name": "Pidgeotto", "types": ["Normal", "Flying"], "hp": 63, "attack": 60, "defense": 55, "speed": 71, "evolves_to": 18},
    {"id": 18, "name": "Pidgeot", "types": ["Normal", "Flying"], "hp": 83, "attack": 80, "defense": 75, "speed": 101, "evolves_to": None},
    {"id": 23, "name": "Ekans", "types": ["Poison"], "hp": 35, "attack": 60, "defense": 44, "speed": 55, "evolves_to": 24},
    {"id": 24, "name": "Arbok", "types": ["Poison"], "hp": 60, "attack": 95, "defense": 69, "speed": 80, "evolves_to": None},
    {"id": 25, "name": "Pikachu", "types": ["Electric"], "hp": 35, "attack": 55, "defense": 40, "speed": 90, "evolves_to": 26},
    {"id": 26, "name": "Raichu", "types": ["Electric"], "hp": 60, "attack": 90, "defense": 55, "speed": 110, "evolves_to": None},
    {"id": 37, "name": "Vulpix", "types": ["Fire"], "hp": 38, "attack": 41, "defense": 40, "speed": 65, "evolves_to": 38},
    {"id": 38, "name": "Ninetales", "types": ["Fire"], "hp": 73, "attack": 76, "defense": 75, "speed": 100, "evolves_to": None},
    {"id": 39, "name": "Jigglypuff", "types": ["Normal", "Fairy"], "hp": 115, "attack": 45, "defense": 20, "speed": 20, "evolves_to": None},
    {"id": 58, "name": "Growlithe", "types": ["Fire"], "hp": 55, "attack": 70, "defense": 45, "speed": 60, "evolves_to": 59},
    {"id": 59, "name": "Arcanine", "types": ["Fire"], "hp": 90, "attack": 110, "defense": 80, "speed": 95, "evolves_to": None},
    {"id": 63, "name": "Abra", "types": ["Psychic"], "hp": 25, "attack": 20, "defense": 15, "speed": 90, "evolves_to": 64},
    {"id": 64, "name": "Kadabra", "types": ["Psychic"], "hp": 40, "attack": 35, "defense": 30, "speed": 105, "evolves_to": 65},
    {"id": 65, "name": "Alakazam", "types": ["Psychic"], "hp": 55, "attack": 50, "defense": 45, "speed": 120, "evolves_to": None},
    {"id": 66, "name": "Machop", "types": ["Fighting"], "hp": 70, "attack": 80, "defense": 50, "speed": 35, "evolves_to": 67},
    {"id": 67, "name": "Machoke", "types": ["Fighting"], "hp": 80, "attack": 100, "defense": 70, "speed": 45, "evolves_to": 68},
    {"id": 68, "name": "Machamp", "types": ["Fighting"], "hp": 90, "attack": 130, "defense": 80, "speed": 55, "evolves_to": None},
    {"id": 74, "name": "Geodude", "types": ["Rock", "Ground"], "hp": 40, "attack": 80, "defense": 100, "speed": 20, "evolves_to": 75},
    {"id": 75, "name": "Graveler", "types": ["Rock", "Ground"], "hp": 55, "attack": 95, "defense": 115, "speed": 35, "evolves_to": 76},
    {"id": 76, "name": "Golem", "types": ["Rock", "Ground"], "hp": 80, "attack": 120, "defense": 130, "speed": 45, "evolves_to": None},
    {"id": 94, "name": "Gengar", "types": ["Ghost", "Poison"], "hp": 60, "attack": 65, "defense": 60, "speed": 110, "evolves_to": None},
    {"id": 123, "name": "Scyther", "types": ["Bug", "Flying"], "hp": 70, "attack": 110, "defense": 80, "speed": 105, "evolves_to": None},
    {"id": 127, "name": "Pinsir", "types": ["Bug"], "hp": 65, "attack": 125, "defense": 100, "speed": 85, "evolves_to": None},
    {"id": 129, "name": "Magikarp", "types": ["Water"], "hp": 20, "attack": 10, "defense": 55, "speed": 80, "evolves_to": 130},
    {"id": 130, "name": "Gyarados", "types": ["Water", "Flying"], "hp": 95, "attack": 125, "defense": 79, "speed": 81, "evolves_to": None},
    {"id": 131, "name": "Lapras", "types": ["Water", "Ice"], "hp": 130, "attack": 85, "defense": 80, "speed": 60, "evolves_to": None},
    {"id": 133, "name": "Eevee", "types": ["Normal"], "hp": 55, "attack": 55, "defense": 50, "speed": 55, "evolves_to": None},
    {"id": 143, "name": "Snorlax", "types": ["Normal"], "hp": 160, "attack": 110, "defense": 65, "speed": 30, "evolves_to": None},
    {"id": 147, "name": "Dratini", "types": ["Dragon"], "hp": 41, "attack": 64, "defense": 45, "speed": 50, "evolves_to": 148},
    {"id": 148, "name": "Dragonair", "types": ["Dragon"], "hp": 61, "attack": 84, "defense": 65, "speed": 70, "evolves_to": 149},
    {"id": 149, "name": "Dragonite", "types": ["Dragon", "Flying"], "hp": 91, "attack": 134, "defense": 95, "speed": 80, "evolves_to": None},
    {"id": 150, "name": "Mewtwo", "types": ["Psychic"], "hp": 106, "attack": 110, "defense": 90, "speed": 130, "evolves_to": None},
    {"id": 151, "name": "Mew", "types": ["Psychic"], "hp": 100, "attack": 100, "defense": 100, "speed": 100, "evolves_to": None},
]


def find_by_id(pokemon_id):
    for pokemon in POKEMON:
        if pokemon["id"] == pokemon_id:
            return pokemon
    return None


def total_stats(pokemon):
    return pokemon["hp"] + pokemon["attack"] + pokemon["defense"] + pokemon["speed"]


def build_evolution_chain(pokemon):
    chain = []
    visited = set()
    current = pokemon
    while True:
        visited.add(current["id"])
        chain.append(current["name"])
        next_id = current["evolves_to"]
        if next_id is None:
            return chain
        if next_id in visited:
            raise ValueError("Evolution chain contains a cycle")
        current = find_by_id(next_id)
        if current is None:
            raise ValueError(f"Evolution target with id {next_id} not found")


@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to the IT4200 Pokemon API!",
        "endpoints": sorted({
            rule.rule for rule in app.url_map.iter_rules()
            if rule.endpoint != "static" and rule.rule != "/"
        })
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/pokemon", methods=["GET"])
def list_pokemon():
    type_filter = request.args.get("type")
    results = POKEMON
    if type_filter:
        results = [p for p in POKEMON if any(
            pokemon_type.lower() == type_filter.lower() for pokemon_type in p["types"]
        )]
    return jsonify({"count": len(results), "pokemon": results})


@app.route("/pokemon/bug", methods=["GET"])
def bug_pokemon():
    results = [p for p in POKEMON if "Bug" in p["types"]]
    return jsonify({"count": len(results), "pokemon": results})


@app.route("/pokemon/<int:pokemon_id>", methods=["GET"])
def get_pokemon(pokemon_id):
    pokemon = find_by_id(pokemon_id)
    if pokemon is None:
        return jsonify({"error": f"Pokemon with id {pokemon_id} not found"}), 404
    return jsonify(pokemon)


@app.route("/pokemon/name/<name>", methods=["GET"])
def get_pokemon_by_name(name):
    for pokemon in POKEMON:
        if pokemon["name"].casefold() == name.casefold():
            return jsonify(pokemon)
    return jsonify({"error": f"Pokemon named {name} not found"}), 404


@app.route("/pokemon/<int:pokemon_id>/evolution", methods=["GET"])
def get_evolution(pokemon_id):
    pokemon = find_by_id(pokemon_id)
    if pokemon is None:
        return jsonify({"error": f"Pokemon with id {pokemon_id} not found"}), 404
    try:
        chain = build_evolution_chain(pokemon)
    except ValueError as error:
        return jsonify({"error": str(error)}), 409
    return jsonify({"id": pokemon_id, "chain": chain})


@app.route("/pokemon/<int:pokemon_id>/stats", methods=["GET"])
def get_stats(pokemon_id):
    pokemon = find_by_id(pokemon_id)
    if pokemon is None:
        return jsonify({"error": f"Pokemon with id {pokemon_id} not found"}), 404
    return jsonify({
        "id": pokemon["id"],
        "name": pokemon["name"],
        "hp": pokemon["hp"],
        "attack": pokemon["attack"],
        "defense": pokemon["defense"],
        "speed": pokemon["speed"],
        "total": total_stats(pokemon),
    })


@app.route("/types", methods=["GET"])
def list_types():
    types = sorted({t for p in POKEMON for t in p["types"]})
    return jsonify({"count": len(types), "types": types})


@app.route("/areas", methods=["GET"])
def list_areas():
    return jsonify({"count": len(AREAS), "areas": AREAS})


@app.route("/areas/<region>", methods=["GET"])
def get_area(region):
    for area in AREAS:
        if area["region"].lower() == region.lower():
            return jsonify(area)
    return jsonify({"error": f"Region {region} not found"}), 404


@app.route("/random", methods=["GET"])
def random_pokemon():
    return jsonify(random.choice(POKEMON))


@app.route("/battle", methods=["GET"])
def battle():
    first_id = request.args.get("first", type=int)
    second_id = request.args.get("second", type=int)
    if first_id is None or second_id is None:
        return jsonify({"error": "Both first and second ids are required"}), 400
    first = find_by_id(first_id)
    second = find_by_id(second_id)
    if first is None or second is None:
        return jsonify({"error": "One or both Pokemon were not found"}), 404
    first_total = total_stats(first)
    second_total = total_stats(second)
    if first_total > second_total:
        winner = first["name"]
    elif second_total > first_total:
        winner = second["name"]
    else:
        winner = "Tie"
    return jsonify({
        "first": {"name": first["name"], "total": first_total},
        "second": {"name": second["name"], "total": second_total},
        "winner": winner,
    })


@app.route("/pokemon", methods=["POST"])
def add_pokemon():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400
    required = ["id", "name", "types", "hp", "attack", "defense", "speed"]
    missing = [field for field in required if field not in data]
    if missing:
        return jsonify({"error": "Missing required fields", "missing": missing}), 400

    errors = {}
    if type(data["id"]) is not int or data["id"] <= 0:
        errors["id"] = "Must be a positive integer"
    if not isinstance(data["name"], str) or not data["name"].strip():
        errors["name"] = "Must be a nonempty string"
    if not isinstance(data["types"], list) or not data["types"]:
        errors["types"] = "Must be a nonempty list of Pokemon types"
    elif any(not isinstance(value, str) or value.strip().lower() not in TYPE_NAMES
             for value in data["types"]):
        errors["types"] = "Each type must be a recognized Pokemon type"
    for field in ("hp", "attack", "defense", "speed"):
        if type(data[field]) is not int or data[field] < 0:
            errors[field] = "Must be a nonnegative integer"
    evolves_to = data.get("evolves_to")
    if evolves_to is not None and (type(evolves_to) is not int or evolves_to <= 0):
        errors["evolves_to"] = "Must be null or a positive integer"
    if errors:
        return jsonify({"error": "Invalid Pokemon data", "details": errors}), 400
    if find_by_id(data["id"]) is not None:
        return jsonify({"error": f"Pokemon with id {data['id']} already exists"}), 409
    pokemon = {
        "id": data["id"],
        "name": data["name"].strip(),
        "types": [TYPE_NAMES[value.strip().lower()] for value in data["types"]],
        "hp": data["hp"],
        "attack": data["attack"],
        "defense": data["defense"],
        "speed": data["speed"],
        "evolves_to": evolves_to,
    }
    try:
        build_evolution_chain(pokemon)
    except ValueError as error:
        return jsonify({"error": str(error), "field": "evolves_to"}), 400
    POKEMON.append(pokemon)
    return jsonify(pokemon), 201


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8000)
