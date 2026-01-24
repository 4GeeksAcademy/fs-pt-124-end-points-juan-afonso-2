"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Character, Planets
from sqlalchemy import select
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/user', methods=['GET'])
def get_users():
    all_users = db.session.execute(select(User)).scalars().all()
    results = list(map(lambda user: user.serialize(), all_users))

    return jsonify(results), 200

@app.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = db.session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()


    return jsonify(user.serialize()), 200

@app.route('/user', methods=['POST'])
def add_user():

    body = request.json

    user = User(email=body['email'],password=body['password'],username=body['username'],firstname=body['firstname'],lastname=body['lastname'])
    db.session.add(user)
    db.session.commit()

    all_users = db.session.execute(select(User)).scalars().all()
    results = list(map(lambda user: user.serialize(), all_users))

    return jsonify(results), 200

@app.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):

    user = db.session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()

    db.session.delete(user)
    db.session.commit()

    response_body = {
        "msg": "You delete the user " + user.username
    }

    return jsonify(response_body), 200

@app.route('/users/<int:user_id>/favorites', methods=['GET']) 
def get_user_favorites(user_id): 
    user = db.session.execute(select(User).where(User.id == user_id)).scalar_one_or_none() 
    if user is None: 
        return jsonify({"msg": "User not found"}), 404 
    
    favorites = { 
        "characters": [c.serialize() for c in user.character], 
        "planets": [p.serialize() for p in user.planets], 
        } 
    
    return jsonify(favorites), 200

@app.route('/users/<int:user_id>/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(user_id, planet_id):
    user = db.session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    planet = db.session.execute(select(Planets).where(Planets.id == planet_id)).scalar_one_or_none()

    if user is None or planet is None:
        return jsonify({"msg": "User or planet not found"}), 404

    user.planets.append(planet)
    db.session.commit()

    return jsonify({"msg": "Planet added to favorites"}), 201

@app.route('/users/<int:user_id>/favorite/character/<int:character_id>', methods=['POST'])
def add_favorite_character(user_id, character_id):
    user = db.session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    character = db.session.execute(select(Character).where(Character.id == character_id)).scalar_one_or_none()

    if user is None or character is None:
        return jsonify({"msg": "User or character not found"}), 404

    user.character.append(character)
    db.session.commit()

    return jsonify({"msg": "Character added to favorites"}), 201

@app.route('/users/<int:user_id>/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(user_id, planet_id):
    user = db.session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    planet = db.session.execute(select(Planets).where(Planets.id == planet_id)).scalar_one_or_none()

    if user is None or planet is None:
        return jsonify({"msg": "User or planet not found"}), 404

    if planet in user.planets:
        user.planets.remove(planet)
        db.session.commit()

    return jsonify({"msg": "Planet removed from favorites"}), 200

@app.route('/users/<int:user_id>/favorite/character/<int:character_id>', methods=['DELETE'])
def delete_favorite_character(user_id, character_id):
    user = db.session.execute(select(User).where(User.id == user_id)).scalar_one_or_none()
    character = db.session.execute(select(Character).where(Character.id == character_id)).scalar_one_or_none()

    if user is None or character is None:
        return jsonify({"msg": "User or character not found"}), 404

    if character in user.character:
        user.character.remove(character)
        db.session.commit()

    return jsonify({"msg": "Character removed from favorites"}), 200


@app.route('/characters', methods=['GET'])
def get_characters():
    all_characters = db.session.execute(select(Character)).scalars().all()
    results = list(map(lambda character: character.serialize(), all_characters))

    return jsonify(results), 200

@app.route('/characters/<int:character_id>', methods=['GET'])
def get_character(character_id):
    character = db.session.execute(select(Character).where(Character.id == character_id)).scalar_one_or_none()


    return jsonify(character.serialize()), 200

@app.route('/characters', methods=['POST'])
def add_character():

    body = request.json

    character = Character(name=body['name'],lastname=body['lastname'])
    db.session.add(character)
    db.session.commit()

    all_characters = db.session.execute(select(Character)).scalars().all()
    results = list(map(lambda character: character.serialize(), all_characters))

    return jsonify(results), 200

@app.route('/characters/<int:character_id>', methods=['DELETE'])
def delete_character(character_id):

    character = db.session.execute(select(Character).where(Character.id == character_id)).scalar_one_or_none()

    db.session.delete(character)
    db.session.commit()

    response_body = {
        "msg": "You delete the character " + character.name
    }

    return jsonify(response_body), 200


@app.route('/planets', methods=['GET'])
def get_planets():
    all_planets = db.session.execute(select(Planets)).scalars().all()
    results = list(map(lambda planets: planets.serialize(), all_planets))

    return jsonify(results), 200

@app.route('/planets/<int:planets_id>', methods=['GET'])
def get_planet(planets_id):
    planets = db.session.execute(select(Planets).where(Planets.id == planets_id)).scalar_one_or_none()


    return jsonify(planets.serialize()), 200

@app.route('/planets', methods=['POST'])
def add_planet():

    body = request.json

    planets = Planets(name=body['name'],population=body['population'],size=body['size'])
    db.session.add(planets)
    db.session.commit()

    all_planets = db.session.execute(select(Planets)).scalars().all()
    results = list(map(lambda planets: planets.serialize(), all_planets))

    return jsonify(results), 200

@app.route('/planets/<int:planets_id>', methods=['DELETE'])
def delete_planet(planets_id):

    planets = db.session.execute(select(Planets).where(Planets.id == planets_id)).scalar_one_or_none()

    db.session.delete(planets)
    db.session.commit()

    response_body = {
        "msg": "You delete the planet " + planets.name
    }

    return jsonify(response_body), 200

# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
