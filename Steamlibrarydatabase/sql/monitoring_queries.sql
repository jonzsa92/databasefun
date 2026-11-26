
-- =====================================================
-- Steam Library Database
-- Pipeline monitoring and data quality queries
-- =====================================================


-- 1. Import status summary

SELECT
    status,
    COUNT(*) AS game_count
FROM achievement_import_status
GROUP BY status
ORDER BY game_count DESC;


-- 2. Detailed import status

SELECT
    g.name,
    s.status,
    s.attempt_count,
    s.http_status,
    s.error_message,
    s.last_attempt_at,
    s.last_success_at
FROM achievement_import_status AS s
JOIN games AS g
    ON s.app_id = g.app_id
ORDER BY s.last_attempt_at DESC NULLS LAST;


-- 3. Processing coverage

SELECT
    l.steam_id,
    COUNT(*) AS played_games,

    COUNT(*) FILTER (
        WHERE s.status = 'SUCCESS'
    ) AS successful,

    COUNT(*) FILTER (
        WHERE s.status = 'NO_STATS'
    ) AS no_stats,

    COUNT(*) FILTER (
        WHERE s.status = 'FAILED'
    ) AS failed,

    COUNT(*) FILTER (
        WHERE s.app_id IS NULL
    ) AS unprocessed,

    ROUND(
        100.0 * COUNT(s.app_id)
        / NULLIF(COUNT(*), 0),
        2
    ) AS processing_coverage_percentage

FROM library AS l
LEFT JOIN achievement_import_status AS s
    ON l.app_id = s.app_id
    AND l.steam_id = s.steam_id
WHERE l.playtime_minutes > 0
GROUP BY l.steam_id;


-- 4. Failed imports requiring investigation

SELECT
    g.name,
    s.attempt_count,
    s.http_status,
    s.error_message,
    s.last_attempt_at
FROM achievement_import_status AS s
JOIN games AS g
    ON s.app_id = g.app_id
WHERE s.status = 'FAILED'
ORDER BY s.last_attempt_at DESC;


-- 5. Duplicate library records

SELECT
    steam_id,
    app_id,
    COUNT(*) AS occurrences
FROM library
GROUP BY steam_id, app_id
HAVING COUNT(*) > 1;


-- 6. Invalid playtime values

SELECT *
FROM library
WHERE playtime_minutes < 0
   OR playtime_minutes IS NULL;


-- 7. Orphan library records

SELECT l.*
FROM library AS l
LEFT JOIN games AS g
    ON l.app_id = g.app_id
WHERE g.app_id IS NULL;


-- 8. Successful imports without achievement records

SELECT s.*
FROM achievement_import_status AS s
WHERE s.status = 'SUCCESS'
    AND NOT EXISTS (
        SELECT 1
        FROM user_achievements AS ua
        WHERE ua.steam_id = s.steam_id
          AND ua.app_id = s.app_id
    );
