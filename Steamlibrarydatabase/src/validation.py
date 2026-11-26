def validate_achievements(definitions, player_records):

    definition_ids = {
        record["api_name"]
        for record in definitions
    }

    player_ids = {
        record["api_name"]
        for record in player_records
    }

    if not definitions:
        raise ValueError("No achievement definitions found")

    if len(definition_ids) != len(definitions):
        raise ValueError("Duplicate achievement definitions found")

    if len(player_ids) != len(player_records):
        raise ValueError("Duplicate player achievements found")

    missing_definitions = player_ids - definition_ids
    missing_player_records = definition_ids - player_ids

    if missing_definitions:
        raise ValueError(
            f"Missing definitions: {missing_definitions}"
        )

    if missing_player_records:
        raise ValueError(
            f"Missing player records: {missing_player_records}"
        )

    print("Achievement data validation passed.")