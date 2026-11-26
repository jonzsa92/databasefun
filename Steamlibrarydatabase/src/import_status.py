
def record_import_status(
    cursor,
    steam_id,
    app_id,
    status,
    http_status=None,
    error_message=None
):

    cursor.execute(
        """
        INSERT INTO achievement_import_status (
            steam_id,
            app_id,
            status,
            last_attempt_at,
            last_success_at,
            attempt_count,
            http_status,
            error_message
        )
        VALUES (
            %(steam_id)s,
            %(app_id)s,
            %(status)s::VARCHAR(30),
            CURRENT_TIMESTAMP,
            CASE
                WHEN %(status)s::VARCHAR(30) = 'SUCCESS'
                THEN CURRENT_TIMESTAMP
                ELSE NULL
            END,
            1,
            %(http_status)s,
            %(error_message)s
        )
        ON CONFLICT (steam_id, app_id)
        DO UPDATE SET
            status = EXCLUDED.status,
            last_attempt_at = EXCLUDED.last_attempt_at,
            last_success_at = COALESCE(
                EXCLUDED.last_success_at,
                achievement_import_status.last_success_at
            ),
            attempt_count =
                achievement_import_status.attempt_count + 1,
            http_status = EXCLUDED.http_status,
            error_message = EXCLUDED.error_message;
        """,
        {
            "steam_id": steam_id,
            "app_id": app_id,
            "status": status,
            "http_status": http_status,
            "error_message": error_message
        }
    )
