import tkinter as tk
from tkinter import ttk, messagebox
import booking


def open_customer(root, customer, logout):

    for widget in root.winfo_children():
        widget.destroy()

    root.title("Taxi Booking System - Customer")
    root.geometry("1050x600")

    tk.Label(
        root,
        text="Customer Dashboard",
        font=("Arial", 22, "bold")
    ).pack(pady=15)

    tk.Label(
        root,
        text="Welcome, " + customer["full_name"],
        font=("Arial", 12)
    ).pack(pady=5)

    columns = (
        "Booking ID", "Pickup", "Destination",
        "Date", "Time", "Duration", "Status"
    )

    tree = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=13
    )

    for column in columns:
        tree.heading(column, text=column)
        tree.column(column, width=130)

    tree.pack(fill="both", expand=True, padx=15, pady=15)

    # Display customer bookings
    def refresh_bookings():

        for item in tree.get_children():
            tree.delete(item)

        try:
            records = booking.get_customer_bookings(
                customer["user_id"]
            )

            for record in records:
                tree.insert(
                    "",
                    "end",
                    values=(
                        record["booking_id"],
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

    # Get selected booking
    def get_selected_booking():

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a booking first."
            )
            return None

        return tree.item(selected[0])["values"]

    # Open booking form
    def book_taxi():

        window = tk.Toplevel(root)
        window.title("Book a Taxi")
        window.geometry("380x430")
        window.resizable(False, False)

        tk.Label(
            window,
            text="New Taxi Booking",
            font=("Arial", 17, "bold")
        ).pack(pady=15)

        labels = [
            "Pickup Location",
            "Destination",
            "Journey Date (YYYY-MM-DD)",
            "Journey Time (HH:MM)",
            "Duration (minutes)"
        ]

        entries = []

        for label in labels:
            tk.Label(window, text=label).pack(pady=4)

            entry = tk.Entry(window, width=32)
            entry.pack(pady=3)

            entries.append(entry)

        def submit_booking():

            success, message = booking.create_booking(
                customer,
                entries[0].get(),
                entries[1].get(),
                entries[2].get(),
                entries[3].get(),
                entries[4].get()
            )

            if success:
                messagebox.showinfo("Success", message)
                window.destroy()
                refresh_bookings()
            else:
                messagebox.showerror("Error", message)

        tk.Button(
            window,
            text="Confirm Booking",
            width=20,
            command=submit_booking
        ).pack(pady=20)

    # Update selected booking
    def update_selected_booking():

        record = get_selected_booking()

        if record is None:
            return

        if record[6] != "Pending":
            messagebox.showwarning(
                "Warning",
                "Only pending bookings can be updated."
            )
            return

        window = tk.Toplevel(root)
        window.title("Update Booking")
        window.geometry("380x350")

        labels = [
            "Pickup Location",
            "Destination",
            "Journey Date (YYYY-MM-DD)",
            "Journey Time (HH:MM)"
        ]

        entries = []

        for index, label in enumerate(labels):

            tk.Label(window, text=label).pack(pady=4)

            entry = tk.Entry(window, width=32)
            entry.pack(pady=3)

            entry.insert(0, str(record[index + 1]))
            entries.append(entry)

        def save_changes():

            success, message = booking.update_booking(
                record[0],
                customer["user_id"],
                entries[0].get(),
                entries[1].get(),
                entries[2].get(),
                entries[3].get()
            )

            if success:
                messagebox.showinfo("Success", message)
                window.destroy()
                refresh_bookings()
            else:
                messagebox.showerror("Error", message)

        tk.Button(
            window,
            text="Save Changes",
            width=20,
            command=save_changes
        ).pack(pady=15)

    # Cancel selected booking
    def cancel_selected_booking():

        record = get_selected_booking()

        if record is None:
            return

        if record[6] != "Pending":
            messagebox.showwarning(
                "Warning",
                "Only pending bookings can be cancelled."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Cancellation",
            "Are you sure you want to cancel this booking?"
        )

        if confirm:

            success, message = booking.cancel_booking(
                record[0],
                customer["user_id"]
            )

            if success:
                messagebox.showinfo("Success", message)
                refresh_bookings()
            else:
                messagebox.showerror("Error", message)

    # Dashboard buttons
    button_frame = tk.Frame(root)
    button_frame.pack(pady=12)

    tk.Button(
        button_frame,
        text="Book Taxi",
        width=15,
        command=book_taxi
    ).grid(row=0, column=0, padx=5)

    tk.Button(
        button_frame,
        text="Update Booking",
        width=15,
        command=update_selected_booking
    ).grid(row=0, column=1, padx=5)

    tk.Button(
        button_frame,
        text="Cancel Booking",
        width=15,
        command=cancel_selected_booking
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