MAIN_MENU_TEXT = (
    "Добро пожаловать в Тайного санту!\n"
    "Выбери действие:"
)

def game_to_text(game: dict) -> str:
    return (
        f"Игра \"{game["title"]}\"\n"
        f"ID: {game["id"]}\n"
        f"Код: {game["invite_code"]}"
    )
