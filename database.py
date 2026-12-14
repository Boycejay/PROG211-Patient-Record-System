
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    try:
        connection = psycopg2.connect(
            host="localhost",
            database="lumleyhospitaldb",
            user="postgres",
            password=os.getenv("DB_PASSWORD"),
            port="5432"
        )

        print("Successfully connected to Lumley Hospital Database!")
        return connection

    except psycopg2.Error as error:
        print("Database connection failed:", error)
        return None
