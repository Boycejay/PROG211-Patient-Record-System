
from database import get_connection


def add_patient(first_name, last_name, date_of_birth,
                gender, phone, email, address,
                emergency_contact, emergency_phone):

    connection = get_connection()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO hospital.patients
            (first_name, last_name, date_of_birth, gender,
             phone, email, address, emergency_contact,
             emergency_phone)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(query, (
            first_name, last_name, date_of_birth, gender,
            phone, email, address, emergency_contact,
            emergency_phone
        ))

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Patient registration failed:", error)
        return False

    finally:
        cursor.close()
        connection.close()


def get_all_patients():

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT patient_id, first_name, last_name,
                   date_of_birth, gender, phone, email, address,
                   emergency_contact, emergency_phone
            FROM hospital.patients
            ORDER BY patient_id
        """)

        patients = cursor.fetchall()
        return patients

    except Exception as error:
        print("Could not retrieve patients:", error)
        return []

    finally:
        cursor.close()
        connection.close()


def update_patient(
    patient_id, first_name, last_name, date_of_birth,
    gender, phone, email, address,
    emergency_contact, emergency_phone
):
    connection = get_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE hospital.patients
            SET first_name = %s,
                last_name = %s,
                date_of_birth = %s,
                gender = %s,
                phone = %s,
                email = %s,
                address = %s,
                emergency_contact = %s,
                emergency_phone = %s
            WHERE patient_id = %s
        """, (
            first_name,
            last_name,
            date_of_birth,
            gender,
            phone,
            email,
            address,
            emergency_contact,
            emergency_phone,
            patient_id
        ))

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        connection.rollback()
        print("Could not update patient:", error)
        return False

    finally:
        if cursor is not None:
            cursor.close()
        connection.close()
