# KONBINI (CONVENIENCE STORE) MANAGEMENT SYSTEM  (Python + MySQL)
# This one file is the whole project. Run:  python store.py

import mysql.connector
from datetime import datetime

# ---------- 1. Connect to MySQL ----------
con = mysql.connector.connect(host="localhost", user="store_user",
                              password="store123", database="store_db")
cur = con.cursor()


# ---------- 2. Login ----------
def login():
    for attempt in range(3):                      # 3 tries allowed
        user = input("Username: ")
        pw = input("Password: ")
        cur.execute("SELECT staff_id, name FROM staff "
                    "WHERE username = %s AND password = SHA2(%s, 256)", (user, pw))
        row = cur.fetchone()
        if row:
            print("Irasshaimase! Welcome,", row[1])
            return row[0]                         # staff_id
        print("Wrong username or password.")
    return None


# ---------- 3. Products ----------
def view_products():
    text = input("Search name/category (Enter to see all): ")
    like = "%" + text + "%"
    cur.execute("SELECT product_id, name, category, price, stock, expiry_date "
                "FROM products WHERE name LIKE %s OR category LIKE %s", (like, like))
    print("\n%-4s %-20s %-9s %6s %6s  %s" % ("ID", "Name", "Category", "Price", "Stock", "Expiry"))
    for r in cur.fetchall():
        print("%-4s %-20s %-9s %6s %6s  %s" % (r[0], r[1], r[2], r[3], r[4], r[5] or "-"))


def add_product():
    name = input("Name: ")
    category = input("Category: ")
    price = int(input("Price (Rs): "))
    stock = int(input("Stock: "))
    reorder = int(input("Reorder level: "))
    expiry = input("Expiry date YYYY-MM-DD (Enter if none): ") or None
    cur.execute("INSERT INTO products (name, category, price, stock, reorder_level, expiry_date) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (name, category, price, stock, reorder, expiry))
    con.commit()
    print("Product added.")


def restock():
    pid = int(input("Product ID: "))
    qty = int(input("Quantity received: "))
    cur.execute("UPDATE products SET stock = stock + %s WHERE product_id = %s", (qty, pid))
    con.commit()
    print("Stock updated.")


def delete_product():
    pid = int(input("Product ID to delete: "))
    cur.execute("DELETE FROM products WHERE product_id = %s", (pid,))
    con.commit()
    print("Product deleted.")


# ---------- 4. Register (billing) ----------
def new_bill(staff_id):
    cart = []                                     # list of (id, name, qty, price)
    while True:
        pid = input("Product ID (Enter to finish): ")
        if pid == "":
            break
        cur.execute("SELECT name, price, stock FROM products WHERE product_id = %s", (pid,))
        item = cur.fetchone()
        if item is None:
            print("No such product.")
            continue
        qty = int(input("Quantity: "))
        if qty < 1 or qty > item[2]:
            print("Only", item[2], "in stock.")
            continue
        cart.append((pid, item[0], qty, item[1]))

    if len(cart) == 0:
        print("Empty bill cancelled.")
        return

    total = 0
    for line in cart:
        total = total + line[2] * line[3]

    try:
        cur.execute("INSERT INTO sales (staff_id, total) VALUES (%s, %s)", (staff_id, total))
        sale_id = cur.lastrowid
        for pid, name, qty, price in cart:
            cur.execute("INSERT INTO sale_items (sale_id, product_id, quantity, price) "
                        "VALUES (%s, %s, %s, %s)", (sale_id, pid, qty, price))
            cur.execute("UPDATE products SET stock = stock - %s WHERE product_id = %s", (qty, pid))
        con.commit()                              # save everything together
    except mysql.connector.Error as err:
        con.rollback()                            # undo everything if something failed
        print("Bill failed:", err)
        return

    # Print the receipt
    print("\n" + "=" * 36)
    print("        KONBINI RECEIPT")
    print("=" * 36)
    print("Bill no:", sale_id, "  ", datetime.now().strftime("%d-%m-%Y %H:%M"))
    print("-" * 36)
    for pid, name, qty, price in cart:
        print("%-18s %2d x %4d = %5d" % (name[:18], qty, price, qty * price))
    print("-" * 36)
    print("TOTAL: Rs %d" % total)
    print("Thank you! Arigatou gozaimashita!")
    print("=" * 36)


# ---------- 5. Reports ----------
def reports():
    print("\n1. Low stock   2. Expiring soon   3. Today's sales   4. Best sellers")
    ch = input("Choice: ")
    if ch == "1":
        cur.execute("SELECT name, stock, reorder_level FROM products "
                    "WHERE stock <= reorder_level")
        print("\nOrder more of these:")
        for r in cur.fetchall():
            print("  %-20s stock %d (reorder at %d)" % r)
    elif ch == "2":
        cur.execute("SELECT name, stock, expiry_date FROM products "
                    "WHERE expiry_date <= DATE_ADD(CURDATE(), INTERVAL 1 DAY) "
                    "ORDER BY expiry_date")
        print("\nExpired or expiring within 1 day (discount or remove):")
        for r in cur.fetchall():
            print("  %-20s stock %d  expires %s" % r)
    elif ch == "3":
        cur.execute("SELECT COUNT(*), IFNULL(SUM(total), 0) FROM sales "
                    "WHERE DATE(sale_date) = CURDATE()")
        bills, money = cur.fetchone()
        print("\nBills today:", bills, "| Sales today: Rs", money)
    elif ch == "4":
        cur.execute("SELECT p.name, SUM(si.quantity) AS sold "
                    "FROM sale_items si JOIN products p ON p.product_id = si.product_id "
                    "GROUP BY p.name ORDER BY sold DESC LIMIT 5")
        print("\nTop sellers:")
        for r in cur.fetchall():
            print("  %-20s %d sold" % r)
    else:
        print("Invalid choice.")


# ---------- 6. Main menu ----------
staff_id = login()
while staff_id:
    print("\n===== KONBINI MENU =====")
    print("1. Billing (new bill)")
    print("2. View / search products")
    print("3. Add product")
    print("4. Restock")
    print("5. Delete product")
    print("6. Reports")
    print("7. Exit")
    choice = input("Choice: ")
    try:
        if choice == "1":
            new_bill(staff_id)
        elif choice == "2":
            view_products()
        elif choice == "3":
            add_product()
        elif choice == "4":
            restock()
        elif choice == "5":
            delete_product()
        elif choice == "6":
            reports()
        elif choice == "7":
            print("Mata ne! (See you!)")
            break
        else:
            print("Invalid choice.")
    except ValueError:
        print("Please type a number where a number is needed.")
    except mysql.connector.Error as err:
        print("Database error:", err)

con.close()
