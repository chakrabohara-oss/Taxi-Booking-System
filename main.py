import tkinter as tk
from tkinter import messagebox

import authentication
import customer
import driver
import admin

# Create the main application window
root = tk.Tk()
root.title("Taxi Booking System")
root.geometry("500x550")
root.resizable(False, False)

# Clear the current screen
def clear_screen():

    for widget in root.winfo_children():
        widget.destroy()


# Display the home screen
def show_home():

    clear_screen()

    tk.Label(
        root,
        text="Taxi Booking System",
        font=("Arial", 24, "bold")
    ).pack(pady=45)

    tk.Label(
        root,
        text="Book your taxi easily",
        font=("Arial", 12)
    ).pack(pady=5)

    tk.Button(
        root,
        text="Customer",
        width=25,
        command=lambda: show_login("Customer")
    ).pack(pady=12)

    tk.Button(
        root,
        text="Driver",
        width=25,
        command=lambda: show_login("Driver")
    ).pack(pady=12)

    tk.Button(
        root,
        text="Administrator",
        width=25,
        command=show_admin_login
    ).pack(pady=12)

    tk.Button(
        root,
        text="Exit",
        width=25,
        command=root.destroy
    ).pack(pady=12)


# Customer or driver login screen
def show_login(role):

    clear_screen()

    tk.Label(
        root,
        text=role + " Login",
        font=("Arial", 22, "bold")
    ).pack(pady=35)

    tk.Label(root, text="Username").pack(pady=5)

    username_entry = tk.Entry(root, width=30)
    username_entry.pack(pady=5)

    tk.Label(root, text="Password").pack(pady=5)

    password_entry = tk.Entry(
        root,
        width=30,
        show="*"
    )
    password_entry.pack(pady=5)

    def login():

        username = username_entry.get().strip()
        password = password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Warning",
                "Please enter username and password."
            )
            return

        user = authentication.login_user(
            username,
            password,
            role
        )

        if user is None:
            messagebox.showerror(
                "Login Failed",
                "Incorrect username or password."
            )
            return

        if role == "Customer":
            customer.open_customer(root, user, show_home)

        elif role == "Driver":
            driver.open_driver(root, user, show_home)

    tk.Button(
        root,
        text="Login",
        width=20,
        command=login
    ).pack(pady=15)

    tk.Button(
        root,
        text="Register",
        width=20,
        command=lambda: show_register(role)
    ).pack(pady=5)

    tk.Button(
        root,
        text="Back",
        width=20,
        command=show_home
    ).pack(pady=5)


# Customer or driver registration screen
def show_register(role):

    clear_screen()

    tk.Label(
        root,
        text=role + " Registration",
        font=("Arial", 22, "bold")
    ).pack(pady=20)

    labels = [
        "Full Name",
        "Email",
        "Username",
        "Password",
        "Confirm Password"
    ]

    entries = []

    for label in labels:

        tk.Label(root, text=label).pack(pady=3)

        if "Password" in label:
            entry = tk.Entry(root, width=30, show="*")
        else:
            entry = tk.Entry(root, width=30)

        entry.pack(pady=3)
        entries.append(entry)

    def register():

        full_name = entries[0].get()
        email = entries[1].get()
        username = entries[2].get()
        password = entries[3].get()
        confirm_password = entries[4].get()

        if password != confirm_password:
            messagebox.showerror(
                "Error",
                "Passwords do not match."
            )
            return

        success, message = authentication.register_user(
            full_name,
            email,
            username,
            password,
            role
        )

        if success:
            messagebox.showinfo("Success", message)
            show_login(role)
        else:
            messagebox.showerror("Error", message)

    tk.Button(
        root,
        text="Register",
        width=20,
        command=register
    ).pack(pady=15)

    tk.Button(
        root,
        text="Back to Login",
        width=20,
        command=lambda: show_login(role)
    ).pack(pady=5)


# Administrator login screen
def show_admin_login():

    clear_screen()

    tk.Label(
        root,
        text="Administrator Login",
        font=("Arial", 22, "bold")
    ).pack(pady=35)

    tk.Label(root, text="Username").pack(pady=5)

    username_entry = tk.Entry(root, width=30)
    username_entry.pack(pady=5)

    tk.Label(root, text="Password").pack(pady=5)

    password_entry = tk.Entry(
        root,
        width=30,
        show="*"
    )
    password_entry.pack(pady=5)

    def login():

        username = username_entry.get()
        password = password_entry.get()

        # administrator login
        if username == "admin" and password == "admin123":

            admin.open_admin(
                root,
                {"full_name": "Administrator"},
                show_home
            )

        else:
            messagebox.showerror(
                "Login Failed",
                "Incorrect administrator username or password."
            )

    tk.Button(
        root,
        text="Login",
        width=20,
        command=login
    ).pack(pady=15)

    tk.Button(
        root,
        text="Back",
        width=20,
        command=show_home
    ).pack(pady=5)


# Test the MySQL connection before opening the application
def start_application():

    try:
        connection = authentication.get_connection()

        if connection.is_connected():
            print("Successfully connected to MySQL!")

        connection.close()

        show_home()
        root.mainloop()

    except Exception as error:

        messagebox.showerror(
            "MySQL Connection Error",
            "Could not connect to the database.\n\n"
            + str(error)
        )

        root.destroy()


# Run the application
start_application()