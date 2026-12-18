import mysql.connector
import hashlib


# Connect to the MySQL database
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Chakra.MySQL@18",
        database="taxi_booking_system"
    )


# Hash the password before saving it
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# Generate the next customer or driver ID
def get_next_user_id(role):
    prefix = "C" if role == "Customer" else "D"

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT user_id
        FROM users
        WHERE role = %s
        ORDER BY CAST(SUBSTRING(user_id, 2) AS UNSIGNED) DESC
        LIMIT 1
        """,
        (role,)
    )

    result = cursor.fetchone()

    if result is None:
        user_id = prefix + "001"
    else:
        number = int(result[0][1:]) + 1
        user_id = prefix + str(number).zfill(3)

    cursor.close()
    connection.close()

    return user_id


# Register a customer or driver
def register_user(full_name, email, username, password, role):

    if not full_name or not email or not username or not password:
        return False, "Please fill in all fields."

    if role not in ("Customer", "Driver"):
        return False, "Invalid user role."

    try:
        connection = get_connection()
        cursor = connection.cursor()

        user_id = get_next_user_id(role)
        password_hash = hash_password(password)

        query = """
            INSERT INTO users
            (user_id, full_name, email, username, password, role)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            user_id,
            full_name.strip(),
            email.strip(),
            username.strip(),
            password_hash,
            role
        )

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return True, "Registration successful!"

    except mysql.connector.IntegrityError:
        return False, "Email or username already exists."

    except mysql.connector.Error as error:
        return False, "Database error: " + str(error)


# Login a customer or driver
def login_user(username, password, role):

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT *
            FROM users
            WHERE username = %s AND role = %s
        """

        cursor.execute(query, (username.strip(), role))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user is None:
            return None

        if user["password"] == hash_password(password):
            return user

        return None

    except mysql.connector.Error as error:
        print("Login error:", error)
        return None


# Get all registered users
def get_all_users(role=None):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if role:
        cursor.execute(
            "SELECT * FROM users WHERE role = %s ORDER BY user_id",
            (role,)
        )
    else:
        cursor.execute(
            "SELECT * FROM users ORDER BY user_id"
        )

    users = cursor.fetchall()

    cursor.close()
    connection.close()

    return users