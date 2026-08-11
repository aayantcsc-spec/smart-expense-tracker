import sqlite3
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt

DB_NAME = "expenses.db"

CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Education", "Health", "Entertainment", "Other"]

def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_type TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_transaction():
    t_type = type_var.get()
    amount = amount_var.get().strip()
    category = category_var.get()
    description = description_var.get().strip()

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Invalid Amount", "Enter a valid amount greater than 0.")
        return

    if not category:
        messagebox.showerror("Missing Category", "Please select a category.")
        return

    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "INSERT INTO transactions (transaction_type, amount, category, description, date) VALUES (?, ?, ?, ?, ?)",
        (t_type, amount, category, description, datetime.now().strftime("%Y-%m-%d"))
    )
    conn.commit()
    conn.close()

    amount_var.set("")
    description_var.set("")
    refresh_data()
    messagebox.showinfo("Success", "Transaction added successfully.")

def get_summary():
    conn = sqlite3.connect(DB_NAME)
    income = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE transaction_type='Income'"
    ).fetchone()[0]
    expense = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE transaction_type='Expense'"
    ).fetchone()[0]
    conn.close()
    return income, expense, income - expense

def refresh_data():
    for row in tree.get_children():
        tree.delete(row)

    conn = sqlite3.connect(DB_NAME)
    rows = conn.execute(
        "SELECT id, transaction_type, amount, category, description, date "
        "FROM transactions ORDER BY id DESC"
    ).fetchall()
    conn.close()

    for row in rows:
        tree.insert("", "end", values=row)

    income, expense, balance = get_summary()
    income_label.config(text=f"Income: ₹{income:,.2f}")
    expense_label.config(text=f"Expenses: ₹{expense:,.2f}")
    balance_label.config(text=f"Balance: ₹{balance:,.2f}")

def delete_selected():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select Transaction", "Select a transaction to delete.")
        return

    item = tree.item(selected[0])
    transaction_id = item["values"][0]

    conn = sqlite3.connect(DB_NAME)
    conn.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
    conn.commit()
    conn.close()
    refresh_data()

def show_category_chart():
    conn = sqlite3.connect(DB_NAME)
    data = conn.execute(
        "SELECT category, SUM(amount) FROM transactions "
        "WHERE transaction_type='Expense' GROUP BY category ORDER BY SUM(amount) DESC"
    ).fetchall()
    conn.close()

    if not data:
        messagebox.showinfo("No Data", "Add some expenses first.")
        return

    categories = [x[0] for x in data]
    amounts = [x[1] for x in data]

    plt.figure(figsize=(8, 5))
    plt.bar(categories, amounts)
    plt.title("Expenses by Category")
    plt.xlabel("Category")
    plt.ylabel("Amount (₹)")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.show()

def show_monthly_chart():
    conn = sqlite3.connect(DB_NAME)
    data = conn.execute(
        "SELECT substr(date, 1, 7) AS month, SUM(amount) "
        "FROM transactions WHERE transaction_type='Expense' "
        "GROUP BY month ORDER BY month"
    ).fetchall()
    conn.close()

    if not data:
        messagebox.showinfo("No Data", "Add some expenses first.")
        return

    months = [x[0] for x in data]
    amounts = [x[1] for x in data]

    plt.figure(figsize=(8, 5))
    plt.plot(months, amounts, marker="o")
    plt.title("Monthly Expenses")
    plt.xlabel("Month")
    plt.ylabel("Amount (₹)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

init_db()

root = tk.Tk()
root.title("Smart Expense Tracker")
root.geometry("950x650")
root.minsize(850, 600)

style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass

title = ttk.Label(root, text="Smart Expense Tracker", font=("Arial", 22, "bold"))
title.pack(pady=15)

form = ttk.LabelFrame(root, text="Add Transaction", padding=12)
form.pack(fill="x", padx=20, pady=5)

type_var = tk.StringVar(value="Expense")
amount_var = tk.StringVar()
category_var = tk.StringVar(value=CATEGORIES[0])
description_var = tk.StringVar()

ttk.Label(form, text="Type").grid(row=0, column=0, padx=5, pady=5, sticky="w")
ttk.Combobox(form, textvariable=type_var, values=["Income", "Expense"], state="readonly", width=15).grid(row=0, column=1, padx=5)

ttk.Label(form, text="Amount (₹)").grid(row=0, column=2, padx=5, pady=5, sticky="w")
ttk.Entry(form, textvariable=amount_var, width=18).grid(row=0, column=3, padx=5)

ttk.Label(form, text="Category").grid(row=1, column=0, padx=5, pady=5, sticky="w")
ttk.Combobox(form, textvariable=category_var, values=CATEGORIES, state="readonly", width=15).grid(row=1, column=1, padx=5)

ttk.Label(form, text="Description").grid(row=1, column=2, padx=5, pady=5, sticky="w")
ttk.Entry(form, textvariable=description_var, width=25).grid(row=1, column=3, padx=5)

ttk.Button(form, text="Add Transaction", command=add_transaction).grid(row=0, column=4, rowspan=2, padx=15)

summary = ttk.Frame(root)
summary.pack(fill="x", padx=20, pady=12)

income_label = ttk.Label(summary, text="Income: ₹0.00", font=("Arial", 13, "bold"))
income_label.pack(side="left", padx=20)

expense_label = ttk.Label(summary, text="Expenses: ₹0.00", font=("Arial", 13, "bold"))
expense_label.pack(side="left", padx=20)

balance_label = ttk.Label(summary, text="Balance: ₹0.00", font=("Arial", 13, "bold"))
balance_label.pack(side="left", padx=20)

table_frame = ttk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=20, pady=5)

columns = ("ID", "Type", "Amount", "Category", "Description", "Date")
tree = ttk.Treeview(table_frame, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=120, anchor="center")

tree.column("Description", width=200)
tree.pack(side="left", fill="both", expand=True)

scroll = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scroll.set)
scroll.pack(side="right", fill="y")

buttons = ttk.Frame(root)
buttons.pack(pady=12)

ttk.Button(buttons, text="Delete Selected", command=delete_selected).pack(side="left", padx=5)
ttk.Button(buttons, text="Category Chart", command=show_category_chart).pack(side="left", padx=5)
ttk.Button(buttons, text="Monthly Chart", command=show_monthly_chart).pack(side="left", padx=5)
ttk.Button(buttons, text="Refresh", command=refresh_data).pack(side="left", padx=5)

refresh_data()
root.mainloop()
