"""All SQL used by the pipeline. Parameters are always bound by the driver."""

# DROP TABLES
songplay_table_drop = "DROP TABLE IF EXISTS songplays"
user_table_drop = "DROP TABLE IF EXISTS users"
song_table_drop = "DROP TABLE IF EXISTS songs"
artist_table_drop = "DROP TABLE IF EXISTS artists"
time_table_drop = "DROP TABLE IF EXISTS time"

# CREATE TABLES
songplay_table_create = """CREATE TABLE IF NOT EXISTS songplays(
    songplay_id SERIAL CONSTRAINT songplay_pk PRIMARY KEY,
    start_time TIMESTAMP NOT NULL REFERENCES time (start_time),
    user_id INT NOT NULL REFERENCES users (user_id),
    level VARCHAR NOT NULL,
    song_id VARCHAR REFERENCES songs (song_id),
    artist_id VARCHAR REFERENCES artists (artist_id),
    session_id INT NOT NULL,
    location VARCHAR,
    user_agent TEXT,
    CONSTRAINT songplay_natural_key UNIQUE (start_time, user_id, session_id)
)"""

user_table_create = """CREATE TABLE IF NOT EXISTS users(
    user_id INT CONSTRAINT users_pk PRIMARY KEY,
    first_name VARCHAR,
    last_name VARCHAR,
    gender CHAR(1),
    level VARCHAR NOT NULL
)"""

song_table_create = """CREATE TABLE IF NOT EXISTS songs(
    song_id VARCHAR CONSTRAINT songs_pk PRIMARY KEY,
    title VARCHAR,
    artist_id VARCHAR REFERENCES artists (artist_id),
    year INT CHECK (year >= 0),
    duration FLOAT
)"""

artist_table_create = """CREATE TABLE IF NOT EXISTS artists(
    artist_id VARCHAR CONSTRAINT artist_pk PRIMARY KEY,
    name VARCHAR,
    location VARCHAR,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6)
)"""

time_table_create = """CREATE TABLE IF NOT EXISTS time(
    start_time TIMESTAMP CONSTRAINT time_pk PRIMARY KEY,
    hour INT NOT NULL CHECK (hour >= 0),
    day INT NOT NULL CHECK (day >= 0),
    week INT NOT NULL CHECK (week >= 0),
    month INT NOT NULL CHECK (month >= 0),
    year INT NOT NULL CHECK (year >= 0),
    weekday VARCHAR NOT NULL
)"""

# INSERT RECORDS (idempotent: re-running the ETL does not duplicate rows)
songplay_table_insert = """INSERT INTO songplays
    (start_time, user_id, level, song_id, artist_id, session_id, location, user_agent)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT ON CONSTRAINT songplay_natural_key DO NOTHING"""

# A user may upgrade or downgrade; keep the latest level.
user_table_insert = """INSERT INTO users (user_id, first_name, last_name, gender, level)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (user_id) DO UPDATE SET level = EXCLUDED.level"""

song_table_insert = """INSERT INTO songs (song_id, title, artist_id, year, duration)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (song_id) DO NOTHING"""

# Artist location and coordinates can change and are refreshed.
artist_table_insert = """INSERT INTO artists (artist_id, name, location, latitude, longitude)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (artist_id) DO UPDATE SET
        location = EXCLUDED.location,
        latitude = EXCLUDED.latitude,
        longitude = EXCLUDED.longitude"""

time_table_insert = """INSERT INTO time
    (start_time, hour, day, week, month, year, weekday)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (start_time) DO NOTHING"""

# FIND SONGS
song_select = """SELECT song_id, artists.artist_id
    FROM songs JOIN artists ON songs.artist_id = artists.artist_id
    WHERE songs.title = %s AND artists.name = %s AND songs.duration = %s"""

# QUERY LISTS (order matters because of foreign keys)
create_table_queries = [
    user_table_create,
    artist_table_create,
    song_table_create,
    time_table_create,
    songplay_table_create,
]
drop_table_queries = [
    songplay_table_drop,
    user_table_drop,
    song_table_drop,
    artist_table_drop,
    time_table_drop,
]
