import os

import requests
from dotenv import load_dotenv


load_dotenv()

STEAM_API_KEY = os.getenv("STEAM_API_KEY")
STEAM_ID = os.getenv("STEAM_ID")

URL = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"


def get_owned_games():
    params = {
        "key": STEAM_API_KEY,
        "steamid": STEAM_ID,
        "include_appinfo": True,
        "include_played_free_games": True,
        "format": "json",
    }

    response = requests.get(URL, params=params)

    response.raise_for_status()

    data = response.json()

    return data["response"]


if __name__ == "__main__":
    library = get_owned_games()

    print(f"Games found: {library.get('game_count', 0)}")

    games = library.get("games", [])

    for game in games[:10]:
        playtime_minutes = game.get("playtime_forever", 0)
        playtime_hours = playtime_minutes / 60

        print(
            f"{game['name']} "
            f"(AppID: {game['appid']}) - "
            f"{playtime_hours:.1f} hours"
    )