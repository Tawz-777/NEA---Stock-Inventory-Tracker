import sqlite3
import tkinter as tk
from tkinter import ttk
from unicodedata import name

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

# Create the main window
root = tk.Tk()
root.title("Inventory Dashboard")

# Create a Treeview to display products
tree = ttk.Treeview(root, columns=("Name", "Category", "Supplier", "Quantity", "Price"), show='headings')
tree.heading("Name", text="Name")
tree.heading("Category", text="Category")
tree.heading("Supplier", text="Supplier")
tree.heading("Quantity", text="Quantity")
tree.heading("Price", text="Price")


# Insert data into the Treeview
for row in fetch_products():
    tree.insert("", tk.END, values=row)

tree.pack(fill=tk.BOTH, expand=True)

# Run the app
root.mainloop()

# Close the database connection when done
conn.close()


def main(window):
    # Clear existing widgets
    for widget in window.winfo_children():
        widget.destroy()

    #set up main window
    window.title("Stock Inventory Tracker")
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

    # Frame for buttons
    button_frame = tk.Frame(window, bg="lightblue")
    button_frame.pack(pady=10)
    
    # Add Product Button
    add_btn = tk.Button(button_frame, text="Add Product", width=15, command=lambda: open_add_window())
    add_btn.grid(row=0, column=0, padx=10)

    # Edit Product Button
    edit_btn = tk.Button(button_frame, text="Edit Product", width=15, command=lambda: open_edit_window())
    edit_btn.grid(row=0, column=1, padx=10)

    # Delete Product Button
    delete_btn = tk.Button(button_frame, text="Delete Product", width=15, command=lambda: delete_selected())
    delete_btn.grid(row=0, column=2, padx=10)

    # Function to open Add Product window
    def open_add_window():
        add_win = tk.Toplevel(window)
        add_win.title("Add New Product")
        add_win.geometry("400x400")
        add_win.configure(bg="white")

        # Labels and Entry fields
        tk.Label(add_win, text="Product Name:").pack(pady=5)
        name_entry = tk.Entry(add_win)
        name_entry.pack()

        tk.Label(add_win, text="Category ID:").pack(pady=5)
        category_entry = tk.Entry(add_win)
        category_entry.pack()

        tk.Label(add_win, text="Supplier ID:").pack(pady=5)
        supplier_entry = tk.Entry(add_win)
        supplier_entry.pack()

        tk.Label(add_win, text="Quantity:").pack(pady=5)
        quantity_entry = tk.Entry(add_win)
        quantity_entry.pack()

        tk.Label(add_win, text="Price:").pack(pady=5)
        price_entry = tk.Entry(add_win)
        price_entry.pack()

        # Submit button
        def submit_product():
            name = name_entry.get()
        category_id = category_entry.get()
        supplier_id = supplier_entry.get()
        quantity = quantity_entry.get()
        price = price_entry.get()

        cursor.execute('''
            INSERT INTO Product (name, category_id, supplier_id, quantity, price)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, category_id, supplier_id, quantity, price))
        conn.commit()

        add_win.destroy()
        tree.delete(*tree.get_children())  # Clear table
        for row in fetch_products():       # Reload table
            tree.insert("", tk.END, values=row)

        tk.Button(add_win, text="Add Product", command=submit_product).pack(pady=20)

    def open_edit_window():
        print("Edit Product clicked")

    def delete_selected():
        print("Delete Product clicked")



    # Close connection when window is closed
    def on_close():
        conn.close()
        window.destroy()

    window.protocol("WM_DELETE_WINDOW", on_close)    
