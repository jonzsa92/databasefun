import os
import requests


from database import get_connection

from import_status import record_import_status


from steam_api import (
    get_game_schema,
    get_player_achievements
)

from transform import (
    transform_game_achievements,
    transform_player_achievements
)

from validation import validate_achievements

class NoStatsError(Exception):
    pass

def import_achievements(app_id):

    steam_id = int(os.getenv("STEAM_ID"))

    # EXTRACT
    schema = get_game_schema(app_id)

    try:
        progress = get_player_achievements(app_id)

    except requests.HTTPError as error:

        response = error.response

        if response is not None and response.status_code == 400:

            try:
                payload = response.json()
            except ValueError:
                payload = {}

            message = (
                payload.get("playerstats", {})
                .get("error", "")
            )

            if (
                message == "Requested app has no stats"
                and schema.get("game") == {}
            ):
                raise NoStatsError(
                    "Steam reports no game statistics"
                ) from None

        raise

    # TRANSFORM
    definitions = transform_game_achievements(
        app_id, schema
    )

    player_records = transform_player_achievements(
        steam_id, app_id, progress
    )
    # LOAD
    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.executemany(
                """
                INSERT INTO achievements (
                    app_id,
                    api_name,
                    display_name,
                    description,
                    hidden
                )
                VALUES (
                    %(app_id)s,
                    %(api_name)s,
                    %(display_name)s,
                    %(description)s,
                    %(hidden)s
                )
                ON CONFLICT (app_id, api_name)
                DO UPDATE SET
                    display_name = EXCLUDED.display_name,
                    description = EXCLUDED.description,
                    hidden = EXCLUDED.hidden;
                """,
                definitions
            )

            cursor.executemany(
                """
                INSERT INTO user_achievements (
                    steam_id,
                    app_id,
                    api_name,
                    achieved,
                    unlock_time
                )
                VALUES (
                    %(steam_id)s,
                    %(app_id)s,
                    %(api_name)s,
                    %(achieved)s,
                    %(unlock_time)s
                )
                ON CONFLICT (
                    steam_id, app_id, api_name
                )
                DO UPDATE SET
                    achieved = EXCLUDED.achieved,
                    unlock_time = EXCLUDED.unlock_time;
                """,
                player_records
            )

            record_import_status(
                cursor,
                steam_id,
                app_id,
                "SUCCESS"
            )

    print(f"Successfully imported achievements for {app_id}.")
    print(f"Achievement definitions: {len(definitions)}")
    print(f"Player achievement records: {len(player_records)}")
    print(
        f"Achievements unlocked: "
        f"{sum(record['achieved'] for record in player_records)}"
    )


if __name__ == "__main__":
    import_achievements(620)