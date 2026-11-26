from import_achievements import (
    import_achievements,
    NoStatsError
)


try:
    import_achievements(359320)

except NoStatsError as error:
    print("Status: NO_STATS")
    print(f"Reason: {error}")