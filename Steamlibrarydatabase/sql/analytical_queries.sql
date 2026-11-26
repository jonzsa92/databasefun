
-- =====================================================
-- Steam Library Database
-- Analytical queries
-- =====================================================


-- 1. Library overview

SELECT
    steam_id,
    COUNT(*) AS total_games,
    COUNT(*) FILTER (
        WHERE playtime_minutes > 0
    ) AS played_games,
    COUNT(*) FILTER (
        WHERE playtime_minutes = 0
    ) AS unplayed_games,
    ROUND(SUM(playtime_minutes) / 60.0, 2)
        AS total_hours_played
FROM library
GROUP BY steam_id;


-- 2. Top 10 most-played games

SELECT
    g.name,
    ROUND(l.playtime_minutes / 60.0, 2)
        AS hours_played
FROM library AS l
JOIN games AS g
    ON l.app_id = g.app_id
ORDER BY l.playtime_minutes DESC
LIMIT 10;


-- 3. Achievement completion per game

SELECT
    ua.steam_id,
    g.name,
    COUNT(*) AS total_achievements,
    COUNT(*) FILTER (
        WHERE ua.achieved = TRUE
    ) AS unlocked_achievements,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE ua.achieved = TRUE
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS completion_percentage
FROM user_achievements AS ua
JOIN games AS g
    ON ua.app_id = g.app_id
GROUP BY ua.steam_id, g.app_id, g.name
ORDER BY completion_percentage DESC;


-- 4. Games with at least one unlocked achievement

SELECT
    ua.steam_id,
    g.name,
    COUNT(*) AS unlocked_achievements
FROM user_achievements AS ua
JOIN games AS g
    ON ua.app_id = g.app_id
WHERE ua.achieved = TRUE
GROUP BY ua.steam_id, g.app_id, g.name
ORDER BY unlocked_achievements DESC;


-- 5. Games with all imported achievements unlocked

SELECT
    ua.steam_id,
    g.name,
    COUNT(*) AS total_achievements
FROM user_achievements AS ua
JOIN games AS g
    ON ua.app_id = g.app_id
GROUP BY ua.steam_id, g.app_id, g.name
HAVING COUNT(*) = COUNT(*) FILTER (
    WHERE ua.achieved = TRUE
);


-- 6. Most recently unlocked achievements

SELECT
    g.name AS game,
    a.display_name AS achievement,
    a.description,
    ua.unlock_time
FROM user_achievements AS ua
JOIN achievements AS a
    ON ua.app_id = a.app_id
    AND ua.api_name = a.api_name
JOIN games AS g
    ON ua.app_id = g.app_id
WHERE ua.achieved = TRUE
ORDER BY ua.unlock_time DESC NULLS LAST
LIMIT 20;
