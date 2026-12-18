import mysql.connector

from authentication import get_connection
from datetime import datetime, timedelta


# Convert MySQL time into HH:MM format
def format_time(value):

    if isinstance(value, timedelta):
        total_seconds = int(value.total_seconds())
        hours = (total_seconds // 3600) % 24
        minutes = (total_seconds % 3600) // 60

        return f"{hours:02d}:{minutes:02d}"

    if hasattr(value, "strftime"):
        return value.strftime("%H:%M")

    return str(value)[:5]


# Generate the next booking ID
def next_booking_id():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT booking_id
        FROM bookings
        ORDER BY CAST(SUBSTRING(booking_id, 2) AS UNSIGNED) DESC
        LIMIT 1
        """
    )

    result = cursor.fetchone()

    if result is None:
        booking_id = "B001"
    else:
        number = int(result[0][1:]) + 1
        booking_id = "B" + str(number).zfill(3)

    cursor.close()
    connection.close()

    return booking_id


# Get all bookings with customer and driver names
def get_all_bookings():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            b.*,
            c.full_name AS customer_name,
            d.full_name AS driver_name
        FROM bookings b
        JOIN users c ON b.customer_id = c.user_id
        LEFT JOIN users d ON b.driver_id = d.user_id
        ORDER BY b.booking_id
    """

    cursor.execute(query)
    records = cursor.fetchall()

    cursor.close()
    connection.close()

    return records


# Get bookings belonging to a customer
def get_customer_bookings(customer_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM bookings
        WHERE customer_id = %s
        ORDER BY journey_date, journey_time
        """,
        (customer_id,)
    )

    records = cursor.fetchall()

    cursor.close()
    connection.close()

    return records


# Get bookings assigned to a driver
def get_driver_bookings(driver_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            b.*,
            u.full_name AS customer_name
        FROM bookings b
        JOIN users u ON b.customer_id = u.user_id
        WHERE b.driver_id = %s
        ORDER BY b.journey_date, b.journey_time
    """

    cursor.execute(query, (driver_id,))
    records = cursor.fetchall()

    cursor.close()
    connection.close()

    return records


# Check whether a driver is available
def driver_is_available(driver_id, date_text, time_text, duration):

    try:
        new_start = datetime.strptime(
            date_text + " " + time_text,
            "%Y-%m-%d %H:%M"
        )

        new_end = new_start + timedelta(minutes=int(duration))

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT *
            FROM bookings
            WHERE driver_id = %s
            AND journey_date = %s
            AND status NOT IN ('Cancelled', 'Completed')
            """,
            (driver_id, date_text)
        )

        records = cursor.fetchall()

        cursor.close()
        connection.close()

        for record in records:

            old_time = format_time(record["journey_time"])

            old_start = datetime.strptime(
                str(record["journey_date"]) + " " + old_time,
                "%Y-%m-%d %H:%M"
            )

            old_end = old_start + timedelta(
                minutes=record["duration_minutes"]
            )

            # Check whether the two journeys overlap
            if new_start < old_end and new_end > old_start:
                return False

        return True

    except (ValueError, TypeError):
        return False


# Create a new taxi booking
def create_booking(
    customer,
    pickup,
    destination,
    date_text,
    time_text,
    duration
):

    if not pickup.strip() or not destination.strip():
        return False, "Please enter pickup and destination."

    if pickup.strip().lower() == destination.strip().lower():
        return False, "Pickup and destination cannot be the same."

    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        datetime.strptime(time_text, "%H:%M")

        duration = int(duration)

        if duration <= 0:
            return False, "Duration must be greater than zero."

    except ValueError:
        return False, "Enter a valid date, time and duration."

    try:
        connection = get_connection()
        cursor = connection.cursor()

        booking_id = next_booking_id()

        query = """
            INSERT INTO bookings (
                booking_id,
                customer_id,
                driver_id,
                pickup_location,
                destination,
                journey_date,
                journey_time,
                duration_minutes,
                status
            )
            VALUES (%s, %s, NULL, %s, %s, %s, %s, %s, 'Pending')
        """

        values = (
            booking_id,
            customer["user_id"],
            pickup.strip(),
            destination.strip(),
            date_text,
            time_text,
            duration
        )

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return True, "Taxi booking created successfully!"

    except mysql.connector.Error as error:
        return False, "Booking error: " + str(error)


# Update a pending booking
def update_booking(
    booking_id,
    customer_id,
    pickup,
    destination,
    date_text,
    time_text
):

    if not pickup.strip() or not destination.strip():
        return False, "Please fill in all fields."

    if pickup.strip().lower() == destination.strip().lower():
        return False, "Pickup and destination cannot be the same."

    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        datetime.strptime(time_text, "%H:%M")

        connection = get_connection()
        cursor = connection.cursor()

        query = """
            UPDATE bookings
            SET pickup_location = %s,
                destination = %s,
                journey_date = %s,
                journey_time = %s
            WHERE booking_id = %s
            AND customer_id = %s
            AND status = 'Pending'
        """

        cursor.execute(
            query,
            (
                pickup.strip(),
                destination.strip(),
                date_text,
                time_text,
                booking_id,
                customer_id
            )
        )

        connection.commit()

        if cursor.rowcount > 0:
            success = True
            message = "Booking updated successfully!"
        else:
            success = False
            message = "Booking not found or cannot be updated."

        cursor.close()
        connection.close()

        return success, message

    except ValueError:
        return False, "Enter a valid date and time."

    except mysql.connector.Error as error:
        return False, "Update error: " + str(error)


# Cancel a pending booking
def cancel_booking(booking_id, customer_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE bookings
        SET status = 'Cancelled'
        WHERE booking_id = %s
        AND customer_id = %s
        AND status = 'Pending'
        """,
        (booking_id, customer_id)
    )

    connection.commit()

    if cursor.rowcount > 0:
        success = True
        message = "Booking cancelled successfully!"
    else:
        success = False
        message = "Booking cannot be cancelled."

    cursor.close()
    connection.close()

    return success, message


# Assign a driver to a booking
def assign_driver(booking_id, driver_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT journey_date, journey_time, duration_minutes
        FROM bookings
        WHERE booking_id = %s AND status = 'Pending'
        """,
        (booking_id,)
    )

    record = cursor.fetchone()

    cursor.close()
    connection.close()

    if record is None:
        return False, "Pending booking not found."

    journey_date = str(record[0])
    journey_time = format_time(record[1])
    duration = record[2]

    if not driver_is_available(
        driver_id,
        journey_date,
        journey_time,
        duration
    ):
        return False, "Driver is not available at that time."

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE bookings
        SET driver_id = %s,
            status = 'Assigned'
        WHERE booking_id = %s
        AND status = 'Pending'
        """,
        (driver_id, booking_id)
    )

    connection.commit()

    success = cursor.rowcount > 0

    cursor.close()
    connection.close()

    if success:
        return True, "Driver assigned successfully!"

    return False, "Could not assign driver."


# Update the journey status
def update_ride_status(booking_id, driver_id, new_status):

    allowed_statuses = {
        "Accepted": "Assigned",
        "Started": "Accepted",
        "Completed": "Started"
    }

    if new_status not in allowed_statuses:
        return False, "Invalid journey status."

    old_status = allowed_statuses[new_status]

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE bookings
        SET status = %s
        WHERE booking_id = %s
        AND driver_id = %s
        AND status = %s
        """,
        (new_status, booking_id, driver_id, old_status)
    )

    connection.commit()

    success = cursor.rowcount > 0

    cursor.close()
    connection.close()

    if success:
        return True, "Journey status updated successfully!"

    return False, "This journey cannot be updated."