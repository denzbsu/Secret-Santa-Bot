import secrets
from itertools import count

games = {}
game_ids = count(1)


def get_game(game_id: int) -> dict | None:
    return games.get(game_id)

def get_all_games() -> list[dict]:
    return list(games.values())

def add_game(game_description: dict) -> None:
    game_id = game_description["id"]
    games[game_id] = game_description

def has_access(game_id: int, user_id: int) -> bool:
    game = get_game(game_id)

    if game is None:
        return False

    return user_id in game["participants"] or user_id == game["owner_id"]

def create_game(owner_id: int, title: str, owner_participates: bool = True) -> dict:
    game_id = next(game_ids)
    invite_code = secrets.token_urlsafe(8)

    participants = [owner_id] if owner_participates else []        

    game = {
        "id": game_id,
        "title": title,
        "owner_id": owner_id,
        "participants": participants,
        "invite_code": invite_code,
        "status": "open"
    }

    add_game(game)

    return game

def add_participant(game_id: int, user_id: int) -> bool:
    game = get_game(game_id)

    if game is None: 
        return False

    if game["status"] != "open":
        return False

    if user_id in game["participants"]:
        return False

    game["participants"].append(user_id)
    return True

def get_user_games(user_id: int) -> list[dict]:
    return [
        game for game in get_all_games()
        if has_access(game["id"], user_id)
    ]
