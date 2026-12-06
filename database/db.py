def get_connection():
    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=60,
        check_same_thread=False
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 60000")

    return connection