# OPTIONAL GUI - a small register screen for the konbini.
# This file is completely independent: it does NOT use store.py.
# If you don't want it, simply delete this file. The project still works.
# Run:  python gui.py   (needs a screen)

import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

con = mysql.connector.connect(host="localhost", user="store_user",
                              password="store123", database="store_db")
cur = con.cursor()
bill = []                      # items on the current bill: (id, name, qty, price)


def load_products():
    """Fill the product table (uses the search box text)."""
    table.delete(*table.get_children())
    like = "%" + search_box.get() + "%"
    cur.execute("SELECT product_id, name, category, price, stock FROM products "
                "WHERE name LIKE %s OR category LIKE %s", (like, like))
    for row in cur.fetchall():
        table.insert("", "end", values=row)


def show_bill():
    """Redraw the bill list and the total."""
    bill_list.delete(0, "end")
    total = 0
    for pid, name, qty, price in bill:
        bill_list.insert("end", "%s  x%d  = %d" % (name, qty, qty * price))
        total = total + qty * price
    total_label.config(text="Total: Rs %d" % total)


def add_to_bill():
    chosen = table.selection()
    if not chosen:
        messagebox.showwarning("Select", "Click a product in the table first.")
        return
    row = table.item(chosen[0])["values"]          # id, name, category, price, stock
    try:
        qty = int(qty_box.get())
    except ValueError:
        messagebox.showerror("Error", "Quantity must be a number.")
        return
    if qty < 1 or qty > row[4]:
        messagebox.showerror("Error", "Only %s in stock." % row[4])
        return
    bill.append((row[0], row[1], qty, row[3]))
    show_bill()


def checkout():
    if len(bill) == 0:
        messagebox.showwarning("Empty", "The bill is empty.")
        return
    total = sum(qty * price for pid, name, qty, price in bill)
    try:
        cur.execute("INSERT INTO sales (staff_id, total) VALUES (1, %s)", (total,))
        sale_id = cur.lastrowid
        for pid, name, qty, price in bill:
            cur.execute("INSERT INTO sale_items (sale_id, product_id, quantity, price) "
                        "VALUES (%s, %s, %s, %s)", (sale_id, pid, qty, price))
            cur.execute("UPDATE products SET stock = stock - %s WHERE product_id = %s",
                        (qty, pid))
        con.commit()
    except mysql.connector.Error as err:
        con.rollback()
        messagebox.showerror("Bill failed", str(err))
        return
    messagebox.showinfo("Thank you!", "Bill %d saved.\nTotal: Rs %d" % (sale_id, total))
    bill.clear()
    show_bill()
    load_products()


def low_stock():
    cur.execute("SELECT name, stock FROM products WHERE stock <= reorder_level")
    lines = ["%s (stock %d)" % row for row in cur.fetchall()]
    messagebox.showinfo("Low stock", "\n".join(lines) or "Everything is well stocked.")


# ---------- Window layout ----------
window = tk.Tk()
window.title("Konbini Register")
window.geometry("850x450")

# Left side: product table
left = tk.Frame(window)
left.pack(side="left", fill="both", expand=True, padx=8, pady=8)

top = tk.Frame(left)
top.pack(fill="x")
tk.Label(top, text="Search:").pack(side="left")
search_box = tk.Entry(top)
search_box.pack(side="left", padx=4)
tk.Button(top, text="Go", command=load_products).pack(side="left")
tk.Button(top, text="Low stock", command=low_stock).pack(side="right")

table = ttk.Treeview(left, columns=("ID", "Name", "Category", "Price", "Stock"),
                     show="headings")
for col in ("ID", "Name", "Category", "Price", "Stock"):
    table.heading(col, text=col)
    table.column(col, width=80)
table.pack(fill="both", expand=True, pady=6)

# Right side: the bill
right = tk.Frame(window)
right.pack(side="right", fill="y", padx=8, pady=8)

tk.Label(right, text="Current bill", font=("Arial", 14, "bold")).pack()
qty_row = tk.Frame(right)
qty_row.pack(pady=4)
tk.Label(qty_row, text="Qty:").pack(side="left")
qty_box = tk.Entry(qty_row, width=5)
qty_box.insert(0, "1")
qty_box.pack(side="left", padx=4)
tk.Button(qty_row, text="Add to bill", command=add_to_bill).pack(side="left")

bill_list = tk.Listbox(right, width=32, height=14)
bill_list.pack(pady=4)
total_label = tk.Label(right, text="Total: 0", font=("Arial", 13, "bold"))
total_label.pack()
tk.Button(right, text="Checkout", command=checkout).pack(pady=6)

load_products()
window.mainloop()
