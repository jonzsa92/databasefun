import requests

from steam_api import (
    get_game_schema,
    get_player_achievements
)

app_id = 359320

for endpoint in (
    get_game_schema,
    get_player_achievements
):
    print(f"\nTesting: {endpoint.__name__}")

    try:
        data = endpoint(app_id)
        print(data)

    except requests.HTTPError as error:
        print(f"HTTP status: {error.response.status_code}")
        print(error.response.text)