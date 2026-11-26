import os
from pprint import pprint

from steam_api import (
    get_game_schema,
    get_player_achievements
)

from transform import (
    transform_game_achievements,
    transform_player_achievements
)


def main():
    app_id = 620
    steam_id = os.getenv("STEAM_ID")

    # Extract
    schema = get_game_schema(app_id)
    progress = get_player_achievements(app_id)

    # Transform
    definitions = transform_game_achievements(
        app_id, schema
    )

    player_records = transform_player_achievements(
        steam_id, app_id, progress
    )

    # Display results
    print("\nACHIEVEMENT DEFINITIONS:")
    pprint(definitions[:3])

    print("\nPLAYER ACHIEVEMENTS:")
    pprint(player_records[:3])

    unlocked = sum(
        record["achieved"]
        for record in player_records
    )

    print(f"\nAchievement definitions: {len(definitions)}")
    print(f"Player achievement records: {len(player_records)}")
    print(f"Achievements unlocked: {unlocked}")


if __name__ == "__main__":
    main()