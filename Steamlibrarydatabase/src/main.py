import os
from datetime import datetime, timezone

from dotenv import load_dotenv

from database import get_connection
from steam_api import get_owned_games


load_dotenv()

STEAM_ID = int(os.getenv("STEAM_ID"))


def convert_last_played(timestamp):
    if not timestamp:
        return None

    return datetime.fromtimestamp(
        timestamp,
        tz=timezone.utc
    ).replace(tzinfo=None)


def import_library():
    library = get_owned_games()
    games = library.get("games", [])

    print(f"Games received from Steam: {len(games)}")

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            for game in games:
                app_id = game["appid"]
                name = game["name"]

                playtime_minutes = game.get(
                    "playtime_forever",
                    0
                )

                playtime_windows_minutes = game.get(
                    "playtime_windows_forever",
                    0
                )

                last_played = convert_last_played(
                    game.get("rtime_last_played", 0)
                )

                # Insert/update game information
                cursor.execute(
                    """
                    INSERT INTO games (
                        app_id,
                        name
                    )
                    VALUES (%s, %s)
                    ON CONFLICT (app_id)
                    DO UPDATE SET
                        name = EXCLUDED.name;
                    """,
                    (
                        app_id,
                        name
                    )
                )

                # Insert/update the library information
                cursor.execute(
                    """
                    INSERT INTO library (
                        steam_id,
                        app_id,
                        playtime_minutes,
                        playtime_windows_minutes,
                        last_played
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (steam_id, app_id)
                    DO UPDATE SET
                        playtime_minutes =
                            EXCLUDED.playtime_minutes,
                        playtime_windows_minutes =
                            EXCLUDED.playtime_windows_minutes,
                        last_played =
                            EXCLUDED.last_played;
                    """,
                    (
                        STEAM_ID,
                        app_id,
                        playtime_minutes,
                        playtime_windows_minutes,
                        last_played
                    )
                )

        connection.commit()

        print(
            f"Successfully imported {len(games)} games "
            "into PostgreSQL."
        )

    except Exception as error:
        connection.rollback()

        print("Import failed:")
        print(error)

    finally:
        connection.close()


if __name__ == "__main__":
    import_library()