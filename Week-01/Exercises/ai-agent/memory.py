"""SQLite preference memory and a review-first offline dreaming exercise."""


def initialize_memory(connection):
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS user_preferences (
            user_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            preference TEXT NOT NULL,
            PRIMARY KEY (user_id, topic)
        );
        CREATE TABLE IF NOT EXISTS episodes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            preference TEXT NOT NULL,
            explicit INTEGER NOT NULL,
            considered INTEGER NOT NULL DEFAULT 0
        );
        """
    )
    connection.commit()


def remember_preference(connection, user_id, topic, preference):
    """Save or replace one durable preference for a user and topic."""
    connection.execute(
        """
        INSERT INTO user_preferences (user_id, topic, preference)
        VALUES (?, ?, ?)
        ON CONFLICT (user_id, topic) DO UPDATE SET preference = excluded.preference
        """,
        (user_id, topic, preference),
    )
    connection.commit()


def get_preference(connection, user_id, topic):
    row = connection.execute(
        "SELECT preference FROM user_preferences WHERE user_id = ? AND topic = ?",
        (user_id, topic),
    ).fetchone()
    return row[0] if row else None


def preference_for_request(connection, user_id, relevant_topic, one_time_override=None):
    """Prefer a one-turn instruction; otherwise read memory for this relevant topic."""
    if one_time_override is not None:
        return one_time_override
    return get_preference(connection, user_id, relevant_topic)


def record_episode(connection, user_id, topic, preference, explicit=False):
    """Record an episode; only an explicit preference can become a dream candidate."""
    cursor = connection.execute(
        """
        INSERT INTO episodes (user_id, topic, preference, explicit)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, topic, preference, int(explicit)),
    )
    connection.commit()
    return cursor.lastrowid


def dream_candidates(connection, user_id):
    """Stage explicit, unreviewed episodes without changing durable memory."""
    rows = connection.execute(
        """
        SELECT id, topic, preference FROM episodes
        WHERE user_id = ? AND explicit = 1 AND considered = 0
        ORDER BY id
        """,
        (user_id,),
    ).fetchall()
    return [{"episode_id": row[0], "topic": row[1], "preference": row[2]} for row in rows]


def approve_dream_candidate(connection, user_id, episode_id):
    """Promote one of this user's staged explicit episodes after approval."""
    row = connection.execute(
        """
        SELECT topic, preference FROM episodes
        WHERE id = ? AND user_id = ? AND explicit = 1 AND considered = 0
        """,
        (episode_id, user_id),
    ).fetchone()
    if row is None:
        raise ValueError("No pending explicit preference episode exists for this user and ID.")

    remember_preference(connection, user_id, row[0], row[1])
    connection.execute("UPDATE episodes SET considered = 1 WHERE id = ?", (episode_id,))
    connection.commit()
