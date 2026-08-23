CREATE TABLE games (
    app_id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);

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