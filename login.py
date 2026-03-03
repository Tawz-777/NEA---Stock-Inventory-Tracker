'''
NEA Project - Tawfeeq Hussain
Title: Stock Inventory tracker and automated restock
'''
import tkinter as tk
import _sqlite3 as sql # Importing sqlite3 for database management
# Login system first
from main_app import main

# Creating the Main window and it's label
rootwin = tk.Tk()
rootwin.title("Login System")
rootwin.geometry("700x500")
 
#Adding the field to enter the username and password
tk.Label(rootwin, text="Username: ").place(x=300, y=110)
user_entry = tk.Entry(rootwin)
user_entry.place(x=300, y=140)

tk.Label(rootwin, text="Password: ").place(x=300, y=170)
pass_entry = tk.Entry(rootwin, show="*")        #Making the pass show as ****
pass_entry.place(x=300, y=200)


# Creating the Login function
def login():
    print("Login function running!")
    status_label = tk.Label(rootwin, text="", fg="black")  # Resetting the status label
    status_label.place(x=320, y=280)  # Repositioning the label to avoid overlap
    username = user_entry.get()
    password = pass_entry.get()
    userfound = False # Flag to mark whether the user ID has been located in the file or not

    try:
        with open('users.txt', 'r') as i:
            for line in i:
                line = line.strip()
                if line == "":
                    continue  #Skips empty lines

                #Each line is assumed to be in the format of username, password. This will be implemented through the register function too
                stored_username, stored_password = line.split(',')
                if username == stored_username and password == stored_password:
                    userfound = True
                    break
    except FileNotFoundError:
        #If the file is not found, skip this code and inform the user.
        status_label.config(text="404 Error: USer data file not found", fg="red")
        return

    if userfound:
        status_label.config(text="Login Successful \n Welcome back!", fg="green")
        main(rootwin)  # Call the main function to start the main application

        # Here you can add code to open the main application window or perform other actions after successful login
    else:
        status_label.config(text="Login Failed! \n Try again", fg="orange")


# Creating a space for the output after the login button is pressed
status_label = tk.Label(rootwin, text="", fg="black")
status_label.place(x=320, y=300)

# Function to call to open registration window
def open_reg():
    regwin = tk.Toplevel(rootwin) # New window on button press

    regwin.title("Register")
    regwin.geometry("800x600")

    tk.Label(regwin, text="Create a new account: ").pack(pady=20)
    tk.Label(regwin, text="Username: ").pack()
    reg_user_entry = tk.Entry(regwin)
    reg_user_entry.pack()

    tk.Label(regwin, text="Enter Password: ").pack()
    reg_pass_entry = tk.Entry(regwin, show="*")
    reg_pass_entry.pack()
    
    msg_label = tk.Label(regwin, text="", fg="black")
    msg_label.pack(pady=10)


    #Registration function
    def Register():
        print("Register function running!")
        new_username = reg_user_entry.get().strip()
        new_password = reg_pass_entry.get().strip()

        if not new_username or not new_password:
            msg_label.config(text="Please make sure both fields are filled out", fg="red")
            return

        try:
            with open("users.txt", 'r') as f:  # Open the file to check for existing users
                existing_users = set() # Using a set to store usernames for faster lookup
                for line in f:
                    if line.strip(): # Check if the line is not empty
                        stored_username, _ = line.strip().split(',')
                        existing_users.add(stored_username) # Add the username to the set

                if new_username in existing_users: # Check if the new username already exists
                    msg_label.config(text="Username already exists", fg="red")
                    return
        except FileNotFoundError:
            # If the file was deleted, ignore the error—new users can still be registered
            pass  

        # Write the new ID and password to the file
        with open("users.txt", "a") as f:
            f.write(f"{new_username},{new_password}\n") # Add the new user credentials

        msg_label.config(text="Registration successful!", fg="green")
        regwin.destroy()  # Close registration window
        
    # Creating the Register button

    tk.Button(regwin, text="Register", command=Register).pack(pady=10)

# Creating the 'Login' & 'Register' button

tk.Button(rootwin, text="Login", command=login).place(x=340, y=250)
tk.Button(rootwin, text=("Register here"), command=open_reg).place(x=322, y=320)


import sqlite3
from tkinter import ttk

def main(window):
    for widget in window.winfo_children():
        widget.destroy()

    window.title("Stock Inventory Tracker")
    window.attributes("-fullscreen", True)
    window.configure(bg="lightblue")

    tk.Label(window, text="Welcome to the Stock Inventory Tracker!", font=("Arial", 24), bg="lightblue").pack(pady=20)

    # Connect to the database
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()

    # Fetch product data
    def fetch_products():
        cursor.execute('''
            SELECT Product.name, Category.category_name, Supplier.name, Product.quantity, Product.price
            FROM Product
            LEFT JOIN Category ON Product.category_id = Category.category_id
            LEFT JOIN Supplier ON Product.supplier_id = Supplier.supplier_id
        ''')
        return cursor.fetchall()

    # Create Treeview to display products
    tree = ttk.Treeview(window, columns=("Name", "Category", "Supplier", "Quantity", "Price"), show='headings')
    tree.heading("Name", text="Name")
    tree.heading("Category", text="Category")
    tree.heading("Supplier", text="Supplier")
    tree.heading("Quantity", text="Quantity")
    tree.heading("Price", text="Price")

    # Insert data into Treeview
    for row in fetch_products():
        tree.insert("", tk.END, values=row)

    tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

    # Close connection when window is closed
    def on_close():
        conn.close()
        window.destroy()

    window.protocol("WM_DELETE_WINDOW", on_close)


# This is the main function that will be called after successful login












# Running the main loop to keep the window open

rootwin.mainloop()
