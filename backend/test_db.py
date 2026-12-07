import mysql.connector
from app.config import DB_CONFIG

try:
    connection = mysql.connector.connect(**DB_CONFIG)

    if connection.is_connected():
        print("Railway MySQL Connected Successfully!")

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")
        print("Database:", cursor.fetchone())

        cursor.close()
        connection.close()

except mysql.connector.Error as error:
    print("Database connection failed:", error)