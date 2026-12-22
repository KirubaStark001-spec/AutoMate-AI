from database.db import init_db, get_connection

init_db()

connection = get_connection()

tables = connection.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

print("Database tables:")
print(tables)

connection.close()
