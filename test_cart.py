from database.db import add_to_cart, get_connection

add_to_cart(2, 1)

connection = get_connection()
items = connection.execute("SELECT * FROM cart").fetchall()

print("Cart items:")
print(items)

connection.close()
