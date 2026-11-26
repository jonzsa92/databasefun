from datetime import datetime, timezone


def convert_timestamp(timestamp):
    if not timestamp:
        return None

    return datetime.fromtimestamp(
        timestamp,
        tz=timezone.utc
    )


def transform_game_achievements(app_id, schema):
    definitions = (
        schema.get("game", {})
        .get("availableGameStats", {})
        .get("achievements", [])
    )

    records = []

    for achievement in definitions:
        record = {
            "app_id": app_id,
            "api_name": achievement["name"],
            "display_name": achievement.get("displayName"),
            "description": achievement.get("description"),
            "hidden": bool(achievement.get("hidden", 0))
        }

        records.append(record)

    return records


def transform_player_achievements(steam_id, app_id, progress):
    playerstats = progress.get("playerstats", {})

    if playerstats.get("success") is not True:
        raise ValueError("Steam achievement request unsuccessful")

    achievements = playerstats.get("achievements", [])

    records = []

    for achievement in achievements:
        record = {
            "steam_id": int(steam_id),
            "app_id": app_id,
            "api_name": achievement["apiname"],
            "achieved": bool(achievement["achieved"]),
            "unlock_time": convert_timestamp(
                achievement.get("unlocktime", 0)
            )
        }

        records.append(record)

    return records