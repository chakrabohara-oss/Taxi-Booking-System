import tkinter as tk
from tkinter import ttk, messagebox
import booking
import authentication


def open_admin(root, admin, logout):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("Taxi Booking System - Administrator")
    root.geometry("1150x620")

    tk.Label(
        root,
        text="Administrator Dashboard",
        font=("Arial", 22, "bold")
    ).pack(pady=15)

    tk.Label(
        root,
        text="Welcome, " + admin["full_name"],
        font=("Arial", 12)
    ).pack(pady=5)

    columns = (
        "Booking ID", "Customer", "Driver",
        "Pickup", "Destination", "Date",
        "Time", "Duration", "Status"
    )

    tree = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=14
    )

    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=120)

    tree.pack(fill="both", expand=True, padx=15, pady=15)

    # Display all bookings
    def refresh_bookings():

        for item in tree.get_children():
            tree.delete(item)

        try:
            records = booking.get_all_bookings()

            for record in records:

                driver_name = record["driver_name"]

                if not driver_name:
                    driver_name = "Not assigned"

                tree.insert(
                    "",
                    "end",
                    values=(
                        record["booking_id"],
                        record["customer_name"],
                        driver_name,
                        record["pickup_location"],
                        record["destination"],
                        record["journey_date"],
                        booking.format_time(record["journey_time"]),
                        record["duration_minutes"],
                        record["status"]
                    )
                )

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    # View registered users
    def view_users():

        window = tk.Toplevel(root)
        window.title("Registered Users")
        window.geometry("750x420")

        tk.Label(
            window,
            text="Registered Users",
            font=("Arial", 18, "bold")
        ).pack(pady=10)

        columns = (
            "User ID", "Full Name", "Email",
            "Username", "Role"
        )

        user_tree = ttk.Treeview(
            window,
            columns=columns,
            show="headings"
        )

        for column in columns:
            user_tree.heading(column, text=column)
            user_tree.column(column, width=140)

        user_tree.pack(fill="both", expand=True, padx=10, pady=10)

        try:
            users = authentication.get_all_users()

            for user in users:
                user_tree.insert(
                    "",
                    "end",
                    values=(
                        user["user_id"],
                        user["full_name"],
                        user["email"],
                        user["username"],
                        user["role"]
                    )
                )

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    # Assign a driver to a selected booking
    def assign_selected_driver():

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a booking."
            )
            return

        record = tree.item(selected[0])["values"]

        if record[8] != "Pending":
            messagebox.showwarning(
                "Warning",
                "Only pending bookings can be assigned."
            )
            return

        window = tk.Toplevel(root)
        window.title("Assign Driver")
        window.geometry("380x230")

        tk.Label(
            window,
            text="Select a Driver",
            font=("Arial", 15, "bold")
        ).pack(pady=15)

        try:
            drivers = authentication.get_all_users("Driver")

            if not drivers:
                messagebox.showwarning(
                    "Warning",
                    "No registered drivers found."
                )
                window.destroy()
                return

            driver_options = {}

            for driver_record in drivers:

                display_name = (
                    driver_record["full_name"]
                    + " (" + driver_record["user_id"] + ")"
                )

                driver_options[display_name] = driver_record["user_id"]

            selected_driver = tk.StringVar()

            driver_box = ttk.Combobox(
                window,
                textvariable=selected_driver,
                values=list(driver_options.keys()),
                state="readonly",
                width=32
            )

            driver_box.pack(pady=10)
            driver_box.current(0)

            def confirm_assignment():

                driver_id = driver_options.get(
                    selected_driver.get()
                )

                success, message = booking.assign_driver(
                    record[0],
                    driver_id
                )

                if success:
                    messagebox.showinfo("Success", message)
                    window.destroy()
                    refresh_bookings()
                else:
                    messagebox.showerror("Error", message)

            tk.Button(
                window,
                text="Assign Driver",
                width=20,
                command=confirm_assignment
            ).pack(pady=15)

        except Exception as error:
            messagebox.showerror("Database Error", str(error))
            window.destroy()

    # Dashboard buttons
    button_frame = tk.Frame(root)
    button_frame.pack(pady=12)

    tk.Button(
        button_frame,
        text="Assign Driver",
        width=16,
        command=assign_selected_driver
    ).grid(row=0, column=0, padx=5)

    tk.Button(
        button_frame,
        text="View Users",
        width=16,
        command=view_users
    ).grid(row=0, column=1, padx=5)

    tk.Button(
        button_frame,
        text="Refresh",
        width=12,
        command=refresh_bookings
    ).grid(row=0, column=2, padx=5)

    tk.Button(
        button_frame,
        text="Logout",
        width=12,
        command=logout
    ).grid(row=0, column=3, padx=5)

    refresh_bookings()