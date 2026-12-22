from database.db import add_user_role_column, make_user_admin

print("=== AutoMate AI Admin Setup ===")

add_user_role_column()

email = input("Enter your registered email: ").strip().lower()

if make_user_admin(email):
    print("SUCCESS: Admin role assigned!")
else:
    print("ERROR: User not found. Register this email first.")
