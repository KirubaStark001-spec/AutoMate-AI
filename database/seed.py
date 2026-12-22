from database.db import get_connection

parts = [
    ("Hyundai i20 Air Filter", "Air Filter", "Hyundai", "i20", 2022, 2026, 450, 20),
    ("Hyundai Creta Brake Pad", "Brake", "Hyundai", "Creta", 2022, 2026, 1200, 15),
    ("Hyundai Venue Oil Filter", "Oil Filter", "Hyundai", "Venue", 2022, 2026, 350, 25),
    ("Tata Nexon Air Filter", "Air Filter", "Tata", "Nexon", 2022, 2026, 500, 18),
    ("Tata Punch Brake Pad", "Brake", "Tata", "Punch", 2022, 2026, 1100, 12),
    ("Maruti Swift Oil Filter", "Oil Filter", "Maruti Suzuki", "Swift", 2022, 2026, 300, 30),
    ("Honda City Air Filter", "Air Filter", "Honda", "City", 2022, 2026, 550, 10)
]

connection = get_connection()

connection.executemany("""
    INSERT INTO parts
    (part_name, category, brand, compatible_model, min_year, max_year, price, stock)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", parts)

connection.commit()
connection.close()

print("7 Sample Automotive Parts Added Successfully!")
