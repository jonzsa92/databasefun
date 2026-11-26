
import os
import time
import argparse
import requests

from database import get_connection
from import_achievements import (
    import_achievements,
    NoStatsError
)
from import_status import record_import_status
from logger import logger


def get_played_games(limit=10):

    steam_id = int(os.getenv("STEAM_ID"))

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT g.app_id, g.name

                FROM library AS l

                JOIN games AS g
                    ON l.app_id = g.app_id

                LEFT JOIN achievement_import_status AS s
                    ON l.steam_id = s.steam_id
                    AND l.app_id = s.app_id

                WHERE l.steam_id = %s
                    AND l.playtime_minutes > 0
                    AND (
                        s.app_id IS NULL

                        OR (
                            s.status = 'FAILED'
                            AND s.attempt_count < 3
                            AND s.last_attempt_at <=
                                CURRENT_TIMESTAMP
                                - INTERVAL '15 minutes'
                            AND (
                                s.http_status IN (
                                    408, 429, 500,
                                    502, 503, 504
                                )
                                OR (
                                    s.http_status IS NULL
                                    AND s.error_message =
                                        'Temporary network failure'
                                )
                            )
                        )
                    )

                ORDER BY l.playtime_minutes DESC,
                         g.app_id

                LIMIT %s;
                """,
                (steam_id, limit)
            )

            return cursor.fetchall()


def save_status(
    steam_id,
    app_id,
    status,
    http_status=None,
    error_message=None
):

    with get_connection() as connection:

        with connection.cursor() as cursor:

            record_import_status(
                cursor,
                steam_id,
                app_id,
                status,
                http_status,
                error_message
            )


def main(limit):

    steam_id = int(os.getenv("STEAM_ID"))

    games = get_played_games(limit)

    successful = 0
    skipped = 0
    failed = 0

    logger.info("Starting achievement batch import")
    logger.info(f"Games selected: {len(games)}")

    for app_id, name in games:

        logger.info(f"Processing: {name} ({app_id})")

        try:
            import_achievements(app_id)

            successful += 1

            logger.info(f"Import successful: {name}")

        except NoStatsError as error:

            save_status(
                steam_id,
                app_id,
                "NO_STATS",
                400,
                str(error)
            )

            skipped += 1

            logger.info(
                f"Skipped {name}: No Steam statistics"
            )

        except requests.RequestException as error:

            status = (
                error.response.status_code
                if error.response is not None
                else None
            )

            if (
                isinstance(
                    error,
                    (requests.Timeout,
                     requests.ConnectionError)
                )
                and not isinstance(
                    error,
                    requests.exceptions.SSLError
                )
            ):
                message = "Temporary network failure"
            else:
                message = (
                    f"API request failed: "
                    f"{type(error).__name__}"
                )

            save_status(
                steam_id,
                app_id,
                "FAILED",
                status,
                message
            )

            failed += 1

            logger.error(
                f"{name}: {message}, "
                f"HTTP status: {status}"
            )

            if status in (401, 403, 429):

                logger.warning(
                    "Stopping batch for investigation"
                )

                break

        except ValueError:

            save_status(
                steam_id,
                app_id,
                "FAILED",
                None,
                "Data validation or transformation failed"
            )

            failed += 1

            logger.warning(
                f"Data validation failed for {name}"
            )

        time.sleep(2)

    logger.info("--- IMPORT SUMMARY ---")
    logger.info(f"Selected: {len(games)}")
    logger.info(f"Successful: {successful}")
    logger.info(f"Skipped: {skipped}")
    logger.info(f"Failed: {failed}")

    logger.info(
        f"Not attempted: "
        f"{len(games) - successful - skipped - failed}"
    )


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Import Steam achievements"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum number of games to process"
    )

    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be at least 1")

    main(args.limit)
