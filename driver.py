import tkinter as tk
from tkinter import ttk, messagebox
import booking


def open_driver(root, driver, logout):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("Taxi Booking System - Driver")
    root.geometry("1050x570")

    tk.Label(
        root,
        text="Driver Dashboard",
        font=("Arial", 22, "bold")
    ).pack(pady=15)

    tk.Label(
        root,
        text="Welcome, " + driver["full_name"],
        font=("Arial", 12)
    ).pack(pady=5)

    columns = (
        "Booking ID", "Customer", "Pickup",
        "Destination", "Date", "Time", "Status"
    )

    tree = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=13
    )

    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=140)

    tree.pack(fill="both", expand=True, padx=15, pady=15)

    # Refresh driver bookings
    def refresh_bookings():

        for item in tree.get_children():
            tree.delete(item)

        try:
            records = booking.get_driver_bookings(
                driver["user_id"]
            )

            for record in records:
                tree.insert(
                    "",
                    "end",
                    values=(
                        record["booking_id"],
                        record["customer_name"],
                        record["pickup_location"],
                        record["destination"],
                        record["journey_date"],
                        booking.format_time(record["journey_time"]),
                        record["status"]
                    )
                )

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    # Update journey status
    def change_status(new_status):

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a booking."
            )
            return

        record = tree.item(selected[0])["values"]

        success, message = booking.update_ride_status(
            record[0],
            driver["user_id"],
            new_status
        )

        if success:
            messagebox.showinfo("Success", message)
            refresh_bookings()
        else:
            messagebox.showerror("Error", message)

    # Buttons
    button_frame = tk.Frame(root)
    button_frame.pack(pady=12)

    tk.Button(
        button_frame,
        text="Accept Booking",
        width=16,
        command=lambda: change_status("Accepted")
    ).grid(row=0, column=0, padx=5)

    tk.Button(
        button_frame,
        text="Start Journey",
        width=16,
        command=lambda: change_status("Started")
    ).grid(row=0, column=1, padx=5)

    tk.Button(
        button_frame,
        text="Complete Journey",
        width=17,
        command=lambda: change_status("Completed")
    ).grid(row=0, column=2, padx=5)

    tk.Button(
        button_frame,
        text="Refresh",
        width=12,
        command=refresh_bookings
    ).grid(row=0, column=3, padx=5)

    tk.Button(
        button_frame,
        text="Logout",
        width=12,
        command=logout
    ).grid(row=0, column=4, padx=5)

    refresh_bookings()