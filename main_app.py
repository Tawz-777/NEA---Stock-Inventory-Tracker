import sqlite3
import tkinter as tk
from tkinter import ttk

# Main application window
def main(window):

    # Clear existing widgets
    for widget in window.winfo_children():
        widget.destroy()

    # -----------------------------
    # Window setup
    # -----------------------------
    window.title("Stock Inventory Tracker")
    window.configure(bg="lightblue")
    window.geometry("1100x650")  # Good size, not fullscreen

    # Center the window
    screen_w = window.winfo_screenwidth()
    screen_h = window.winfo_screenheight()
    x = (screen_w // 2) - (1100 // 2)
    y = (screen_h // 2) - (650 // 2)
    window.geometry(f"1100x650+{x}+{y}")

    # Title
    tk.Label(
        window,
        text="Welcome to the Stock Inventory Tracker!",
        font=("Arial", 24),
        bg="lightblue"
    ).pack(pady=20)

    # -----------------------------
    # Database connection
    # -----------------------------
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()

    def fetch_products():
        cursor.execute('''
            SELECT Product.product_id, Product.name, Category.category_name, Supplier.name,
                   Product.quantity, Product.price, Product.min_quantity
            FROM Product
            LEFT JOIN Category ON Product.category_id = Category.category_id
            LEFT JOIN Supplier ON Product.supplier_id = Supplier.supplier_id
        ''')
        return cursor.fetchall()

    # -----------------------------
    # Button bar (top)
    # -----------------------------
    button_frame = tk.Frame(window, bg="lightblue")
    button_frame.pack(pady=10)

    tk.Button(button_frame, text="Add Product", width=15,
              command=lambda: open_add_window()).grid(row=0, column=0, padx=10)

    tk.Button(button_frame, text="Edit Product", width=15,
              command=lambda: open_edit_product()).grid(row=0, column=1, padx=10)

    tk.Button(button_frame, text="Delete Product", width=15,
              command=lambda: delete_selected()).grid(row=0, column=2, padx=10)

    tk.Button(button_frame, text="View Suppliers", width=15,
              command=lambda: open_suppliers_window()).grid(row=0, column=3, padx=10)

    tk.Button(button_frame, text="Transactions", width=15,
              command=lambda: open_transactions_window()).grid(row=0, column=4, padx=10)

    # -----------------------------
    # Product table
    # -----------------------------
    tree = ttk.Treeview(
        window,
        columns=("ID", "Name", "Category", "Supplier", "Quantity", "Price", "MinQty"),
        show='headings'
    )

    for col in ("ID", "Name", "Category", "Supplier", "Quantity", "Price", "MinQty"): # Use of for loop to create headings and set column widths more efficiently
        tree.heading(col, text=col)
        tree.column(col, width=120)

    def refresh_table():
        tree.delete(*tree.get_children())

        for row in fetch_products():
            product_id, name, category, supplier, qty, price, min_qty = row

            tag = "low" if qty < min_qty else "normal"

            tree.insert("", tk.END, values=row, tags=(tag,))

        tree.tag_configure("low", background="tomato")
        tree.tag_configure("normal", background="white")

        tree.column("ID", width=0, stretch=False)

    refresh_table()
    tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)


    # -----------------------------
    # Feature functions
    #------------------------------

    # Add Product function
    def open_add_window():
        add_win = tk.Toplevel(window)
        add_win.title("Add New Product")
        add_win.geometry("400x400")
        add_win.configure(bg="white")

        # --- Fetch categories and suppliers ---
        cursor.execute("SELECT category_id, category_name FROM Category")
        categories = cursor.fetchall()

        cursor.execute("SELECT supplier_id, name FROM Supplier")
        suppliers = cursor.fetchall()

        # --- Product Name ---
        tk.Label(add_win, text="Product Name:", bg="white").pack(pady=5)
        name_entry = tk.Entry(add_win)
        name_entry.pack()

        # --- Category Dropdown ---
        tk.Label(add_win, text="Category:", bg="white").pack(pady=5)
        category_var = tk.StringVar()
        category_dropdown = ttk.Combobox(add_win, textvariable=category_var,
                                        values=[c[1] for c in categories]) # as c cycles through categories, c[1] is the name field to show in dropdown
        category_dropdown.pack()

        # --- Supplier Dropdown ---
        tk.Label(add_win, text="Supplier:", bg="white").pack(pady=5)
        supplier_var = tk.StringVar()
        supplier_dropdown = ttk.Combobox(add_win, textvariable=supplier_var,
                                        values=[s[1] for s in suppliers]) # as s cycles through suppliers, s[1] is the name field to show in dropdown
        supplier_dropdown.pack()

        # --- Quantity ---
        tk.Label(add_win, text="Quantity:", bg="white").pack(pady=5)
        quantity_entry = tk.Entry(add_win)
        quantity_entry.pack()

        # --- Price ---
        tk.Label(add_win, text="Price:", bg="white").pack(pady=5)
        price_entry = tk.Entry(add_win)
        price_entry.pack()

        # --- Min. Qty ---
        tk.Label(add_win, text="Minimum Quantity", bg="white").pack()
        min_qty_entry = tk.Entry(add_win)
        min_qty_entry.pack()

        # --- Save Product function ---
        def save_product():
            name = name_entry.get()
            category_name = category_var.get()
            supplier_name = supplier_var.get()
            quantity = quantity_entry.get()
            price = price_entry.get()
            min_qty = int(min_qty_entry.get())

            # Get IDs from names
            cursor.execute("SELECT category_id FROM Category WHERE category_name = ?", (category_name,))
            category_id = cursor.fetchone()[0]

            cursor.execute("SELECT supplier_id FROM Supplier WHERE name = ?", (supplier_name,))
            supplier_id = cursor.fetchone()[0]

            cursor.execute('''
                INSERT INTO Product (name, category_id, supplier_id, quantity, price, min_quantity)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, category_id, supplier_id, quantity, price, min_qty))

            conn.commit()
            add_win.destroy()
            refresh_table()

        tk.Button(add_win, text="Save Product", command=save_product).pack(pady=20)

    # Adding feature to edit selected product 
    def open_edit_product():
        selected = tree.selection()
        if not selected:
            return  # nothing selected

        # Get selected row values
        values = tree.item(selected[0], "values")
        product_id = values[0]  # assuming first column is product_id
        name = values[1]
        category = values[2]
        supplier = values[3]
        quantity = values[4]
        price = values[5]
        current_min_qty = values[6]

        edit_win = tk.Toplevel(window)
        edit_win.title("Edit Product")
        edit_win.geometry("400x400")
        edit_win.configure(bg="white")

        # --- Name ---
        tk.Label(edit_win, text="Product Name:", bg="white").pack(pady=5)
        name_entry = tk.Entry(edit_win)
        name_entry.insert(0, name)
        name_entry.pack()

        # --- Category ---
        tk.Label(edit_win, text="Category:", bg="white").pack(pady=5)
        cursor.execute("SELECT category_name FROM Category")
        categories = [row[0] for row in cursor.fetchall()]
        category_var = tk.StringVar(edit_win)
        category_var.set(category)
        tk.OptionMenu(edit_win, category_var, *categories).pack()

        # --- Supplier ---
        tk.Label(edit_win, text="Supplier:", bg="white").pack(pady=5)
        cursor.execute("SELECT name FROM Supplier")
        suppliers = [row[0] for row in cursor.fetchall()]
        supplier_var = tk.StringVar(edit_win)
        supplier_var.set(supplier)
        tk.OptionMenu(edit_win, supplier_var, *suppliers).pack()

        # --- Quantity ---
        tk.Label(edit_win, text="Quantity:", bg="white").pack(pady=5)
        quantity_entry = tk.Entry(edit_win)
        quantity_entry.insert(0, quantity)
        quantity_entry.pack()

        # --- Price ---
        tk.Label(edit_win, text="Price:", bg="white").pack(pady=5)
        price_entry = tk.Entry(edit_win)
        price_entry.insert(0, price)
        price_entry.pack()

        # --- Min.Qty ---
        tk.Label(edit_win, text="Minimum Quantity:", bg="white").pack()
        min_qty_entry = tk.Entry(edit_win)
        min_qty_entry.insert(0, current_min_qty)
        min_qty_entry.pack()


        # --- Save button ---
        def save_changes():
            new_name = name_entry.get()
            new_category = category_var.get()
            new_supplier = supplier_var.get()
            new_quantity = quantity_entry.get()
            new_price = price_entry.get()
            new_min_qty = min_qty_entry.get()

                # Convert category name → category_id
            cursor.execute("SELECT category_id FROM Category WHERE category_name = ?", (new_category,))
            category_id = cursor.fetchone()[0]

            # Convert supplier name → supplier_id
            cursor.execute("SELECT supplier_id FROM Supplier WHERE name = ?", (new_supplier,))
            supplier_id = cursor.fetchone()[0]

            cursor.execute("""
                UPDATE Product
                SET name=?, category_id=?, supplier_id=?, quantity=?, price=?, min_quantity=?
                WHERE product_id=?
            """, (new_name, category_id, supplier_id, new_quantity, new_price, new_min_qty, product_id))

            conn.commit()
            refresh_table()
            edit_win.destroy()

        tk.Button(edit_win, text="Save Changes", command=save_changes).pack(pady=20)

    # Adding feature to delete a selected item

    def delete_selected():
        selected = tree.selection()
        if not selected:
            return  # nothing selected = no action

        # Get product name from the selected row
        values = tree.item(selected[0], "values")
        product_id = values[0]

        # Delete from database
        cursor.execute("DELETE FROM Product WHERE product_id = ?", (product_id,)) # Assuming product names are unique for simplicity
        conn.commit()

        refresh_table() #Update the table after deletion

    # Adding feature to view and add new suppliers

    def open_suppliers_window():
        sup_win = tk.Toplevel(window)
        sup_win.title("Suppliers")
        sup_win.geometry("400x400")
        sup_win.configure(bg="white")

        # Table
        sup_tree = ttk.Treeview(
            sup_win,
            columns=("ID", "Name"),
            show="headings"
        )
        for col in ("ID", "Name"):
            sup_tree.heading(col, text=col)
            sup_tree.column(col, width=120)

        sup_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Load suppliers
        cursor.execute("SELECT supplier_id, name FROM Supplier")
        for row in cursor.fetchall():
            sup_tree.insert("", tk.END, values=row)

        # Add Supplier Section
        tk.Label(sup_win, text="Add New Supplier", bg="white", font=("Arial", 12, "bold")).pack(pady=10)

        tk.Label(sup_win, text="Name:", bg="white").pack()
        name_entry = tk.Entry(sup_win)
        name_entry.pack()

        def save_supplier():
            name = name_entry.get().strip()

            if name:
                cursor.execute("INSERT INTO Supplier (name) VALUES (?)", (name,))
                conn.commit()

                # Refresh table
                sup_tree.insert("", tk.END, values=(cursor.lastrowid, name))

                name_entry.delete(0, tk.END)

        tk.Button(sup_win, text="Add Supplier", command=save_supplier).pack(pady=10)
    
    # Adding function to sale and purchase transactions
    def open_transactions_window():
        trans_win = tk.Toplevel(window)
        trans_win.title("Log Transaction")
        trans_win.geometry("400x400")
        trans_win.configure(bg="white")

        # Select Product
        tk.Label(trans_win, text="Select Product:", bg="white").pack(pady=5)

        cursor.execute("SELECT product_id, name FROM Product")
        products = cursor.fetchall()

        product_var = tk.StringVar()
        product_dropdown = ttk.Combobox(
            trans_win,
            textvariable=product_var,
            values=[f"{p[0]} - {p[1]}" for p in products]
        )
        product_dropdown.pack()

        # Transaction Type
        tk.Label(trans_win, text="Transaction Type:", bg="white").pack(pady=5)

        type_var = tk.StringVar()
        type_dropdown = ttk.Combobox(
            trans_win,
            textvariable=type_var,
            values=["Sale", "Purchase"]
        )
        type_dropdown.pack()

        # Quantity
        tk.Label(trans_win, text="Quantity:", bg="white").pack(pady=5)
        qty_entry = tk.Entry(trans_win)
        qty_entry.pack()

        # Save Transaction
        def save_transaction():
            selected = product_var.get()
            if not selected:
                return

            product_id = int(selected.split(" - ")[0])
            trans_type = type_var.get()
            qty = int(qty_entry.get())

            # Convert UI type → DB type
            db_type = "OUT" if trans_type == "Sale" else "IN"

            # Prevent negative stock
            if db_type == "OUT":
                cursor.execute("SELECT quantity FROM Product WHERE product_id = ?", (product_id,))
                current_qty = cursor.fetchone()[0]

                if qty > current_qty:
                    tk.messagebox.showerror("Error", "Not enough stock for this sale.")
                    return
                
            # Insert into Transactions table
            cursor.execute("""
                INSERT INTO Transactions (product_id, type, quantity, date)
                VALUES (?, ?, ?, datetime('now'))
            """, (product_id, db_type, qty))

            # Update product quantity
            if trans_type == "Sale":
                cursor.execute("UPDATE Product SET quantity = quantity - ? WHERE product_id = ?", (qty, product_id))
            else:
                cursor.execute("UPDATE Product SET quantity = quantity + ? WHERE product_id = ?", (qty, product_id))

            conn.commit()
            refresh_table()
            trans_win.destroy()

        tk.Button(trans_win, text="Save Transaction", command=save_transaction).pack(pady=20)



    # -----------------------------
    # Close DB on exit
    # -----------------------------
    def on_close():
        conn.close()
        window.destroy()

    window.protocol("WM_DELETE_WINDOW", on_close)