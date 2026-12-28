import csv
import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import matplotlib.pyplot as plt

DB = "expenses.db"
FIELDS = ["date", "category", "amount", "note"]

first_run = not os.path.exists(DB)
db = sqlite3.connect(DB)
db.execute("""CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT, category TEXT, amount REAL, note TEXT)""")

# copy old CSV data only the first time
if first_run and os.path.exists("expenses.csv"):
    with open("expenses.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            db.execute("INSERT INTO expenses (date, category, amount, note) VALUES (?, ?, ?, ?)",
                       [row[k] for k in FIELDS])
db.commit()


def refresh():
    table.delete(*table.get_children())
    total = 0
    for row in db.execute("SELECT id, date, category, amount, note FROM expenses"):
        table.insert("", "end", iid=str(row[0]), values=row[1:])
        total += row[3]
    total_label.config(text=f"Total: {total:.2f}")


def clear_boxes():
    for box in (category_entry, amount_entry, note_entry):
        box.delete(0, "end")


def read_boxes():
    category = category_entry.get().strip()
    if not category:
        messagebox.showerror("Error", "Please enter a category.")
        return None
    try:
        amount = float(amount_entry.get())
    except ValueError:
        messagebox.showerror("Error", "Please enter a number for the amount.")
        return None
    if not amount > 0:
        messagebox.showerror("Error", "Amount must be greater than 0.")
        return None
    return category, amount, note_entry.get()


def add():
    data = read_boxes()
    if data is None:
        return
    db.execute("INSERT INTO expenses (date, category, amount, note) VALUES (?, ?, ?, ?)",
               (str(date.today()), *data))
    db.commit()
    refresh()
    clear_boxes()


def fill_boxes(event):
    selected = table.selection()
    if not selected:
        return
    row = db.execute("SELECT category, amount, note FROM expenses WHERE id = ?",
                     (selected[0],)).fetchone()
    clear_boxes()
    category_entry.insert(0, row[0])
    amount_entry.insert(0, row[1])
    note_entry.insert(0, row[2])


def update():
    selected = table.selection()
    if not selected:
        messagebox.showinfo("Edit", "Please select an expense.")
        return
    data = read_boxes()
    if data is None:
        return
    db.execute("UPDATE expenses SET category = ?, amount = ?, note = ? WHERE id = ?",
               (*data, selected[0]))
    db.commit()
    refresh()
    clear_boxes()


def delete():
    selected = table.selection()
    if not selected:
        messagebox.showinfo("Delete", "Please select an expense.")
        return
    db.execute("DELETE FROM expenses WHERE id = ?", (selected[0],))
    db.commit()
    refresh()
    clear_boxes()


def show_chart():
    rows = db.execute("SELECT lower(trim(category)), SUM(amount) FROM expenses "
                      "GROUP BY lower(trim(category))").fetchall()
    if not rows:
        messagebox.showinfo("Chart", "No expenses yet.")
        return
    plt.bar([r[0] for r in rows], [r[1] for r in rows])
    plt.title("Category-wise Expenses")
    plt.xlabel("Category")
    plt.ylabel("Amount")
    plt.show()


window = tk.Tk()
window.title("Expense Tracker (SQLite)")

tk.Label(window, text="Category").grid(row=0, column=0, padx=5, pady=5)
category_entry = tk.Entry(window)
category_entry.grid(row=0, column=1)

tk.Label(window, text="Amount").grid(row=1, column=0, padx=5, pady=5)
amount_entry = tk.Entry(window)
amount_entry.grid(row=1, column=1)

tk.Label(window, text="Note").grid(row=2, column=0, padx=5, pady=5)
note_entry = tk.Entry(window)
note_entry.grid(row=2, column=1)

tk.Button(window, text="Add Expense", command=add).grid(row=3, column=0, pady=5)
tk.Button(window, text="Update Selected", command=update).grid(row=3, column=1)
tk.Button(window, text="Delete Selected", command=delete).grid(row=4, column=0, pady=5)
tk.Button(window, text="Show Chart", command=show_chart).grid(row=4, column=1)

table = ttk.Treeview(window, columns=FIELDS, show="headings")
for name in FIELDS:
    table.heading(name, text=name.title())
    table.column(name, width=120)
table.grid(row=5, column=0, columnspan=2, padx=10, pady=10)
table.bind("<<TreeviewSelect>>", fill_boxes)

total_label = tk.Label(window)
total_label.grid(row=6, column=0, columnspan=2, pady=5)

refresh()
window.mainloop()