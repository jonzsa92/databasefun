
-- =====================================================
-- Steam Library Database
-- PostgreSQL database schema
-- =====================================================


-- =====================================================
-- 1. Games
-- Stores general Steam game information
-- =====================================================

CREATE TABLE games (
    app_id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);


-- =====================================================
-- 2. Library
-- Stores account-specific game information and playtime
-- =====================================================

CREATE TABLE library (
    steam_id BIGINT NOT NULL,
    app_id INTEGER NOT NULL,
    playtime_minutes INTEGER NOT NULL DEFAULT 0,
    playtime_windows_minutes INTEGER NOT NULL DEFAULT 0,
    last_played TIMESTAMP NULL,

    PRIMARY KEY (steam_id, app_id),

    CONSTRAINT fk_library_game
        FOREIGN KEY (app_id)
        REFERENCES games(app_id)
);


-- =====================================================
-- 3. Achievements
-- Stores game-specific achievement definitions
-- =====================================================

CREATE TABLE achievements (
    app_id INTEGER NOT NULL,
    api_name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    hidden BOOLEAN NOT NULL DEFAULT FALSE,

    PRIMARY KEY (app_id, api_name),

    CONSTRAINT fk_achievement_game
        FOREIGN KEY (app_id)
        REFERENCES games(app_id)
        ON DELETE CASCADE
);


-- =====================================================
-- 4. User achievements
-- Stores account-specific achievement progress
-- =====================================================

CREATE TABLE user_achievements (
    steam_id BIGINT NOT NULL,
    app_id INTEGER NOT NULL,
    api_name VARCHAR(255) NOT NULL,
    achieved BOOLEAN NOT NULL DEFAULT FALSE,
    unlock_time TIMESTAMPTZ,

    PRIMARY KEY (steam_id, app_id, api_name),

    CONSTRAINT fk_user_achievement
        FOREIGN KEY (app_id, api_name)
        REFERENCES achievements(app_id, api_name)
        ON DELETE CASCADE,

    CONSTRAINT fk_user_library
        FOREIGN KEY (steam_id, app_id)
        REFERENCES library(steam_id, app_id)
        ON DELETE CASCADE
);


-- =====================================================
-- 5. Achievement import status
-- Stores operational metadata and import outcomes
-- =====================================================

CREATE TABLE achievement_import_status (
    steam_id BIGINT NOT NULL,
    app_id INTEGER NOT NULL,
    status VARCHAR(30) NOT NULL,
    last_attempt_at TIMESTAMPTZ,
    last_success_at TIMESTAMPTZ,
    attempt_count INTEGER NOT NULL DEFAULT 0,
    http_status INTEGER,
    error_message TEXT,

    PRIMARY KEY (steam_id, app_id),

    CONSTRAINT fk_import_library
        FOREIGN KEY (steam_id, app_id)
        REFERENCES library(steam_id, app_id)
        ON DELETE CASCADE,

    CONSTRAINT chk_import_status
        CHECK (status IN (
            'SUCCESS',
            'NO_STATS',
            'FAILED'
        ))
);
