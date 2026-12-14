
from database import get_connection

connection = get_connection()

if connection:
    print("Lumley Hospital Management System is connected.")

    connection.close()
    print("Database connection closed.")
else:
    print("Please check your database settings.")
