from games import (
    create_game,
    add_participant,
    get_user_games,
    get_game,
    has_access
)

game = create_game(
    owner_id=123,
    title="Test game",
    owner_participates=False
)

game_id = game["id"]

assert game["owner_id"] == 123
assert game["participants"] == []
assert game["status"] == "open"

assert has_access(game_id, 123)
assert not has_access(game_id, 456)

assert add_participant(game_id, 456)
assert not add_participant(game_id, 456)

assert has_access(game_id, 456)

assert game in get_user_games(123)
assert game in get_user_games(456)
assert game not in get_user_games(789)

assert get_game(99999) is None
assert not has_access(99999, 123)

print("All tests passed!")
