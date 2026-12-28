import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import matplotlib.pyplot as plt

FILE = "expenses.csv"
FIELDS = ["date", "category", "amount", "note"]

expenses = []
if os.path.exists(FILE):
    with open(FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["amount"] = float(row["amount"])
            expenses.append(row)


def save():
    with open(FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(expenses)


def refresh():
    table.delete(*table.get_children())
    total = 0
    for i, e in enumerate(expenses):
        table.insert("", "end", iid=str(i), values=[e[k] for k in FIELDS])
        total += e["amount"]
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
    return {"category": category, "amount": amount, "note": note_entry.get()}


def add():
    data = read_boxes()
    if data is None:
        return
    data["date"] = str(date.today())
    expenses.append(data)
    save()
    refresh()
    clear_boxes()


def fill_boxes(event):
    selected = table.selection()
    if not selected:
        return
    e = expenses[int(selected[0])]
    clear_boxes()
    category_entry.insert(0, e["category"])
    amount_entry.insert(0, e["amount"])
    note_entry.insert(0, e["note"])


def update():
    selected = table.selection()
    if not selected:
        messagebox.showinfo("Edit", "Please select an expense.")
        return
    data = read_boxes()
    if data is None:
        return
    expenses[int(selected[0])].update(data)
    save()
    refresh()
    clear_boxes()


def delete():
    selected = table.selection()
    if not selected:
        messagebox.showinfo("Delete", "Please select an expense.")
        return
    expenses.pop(int(selected[0]))
    save()
    refresh()
    clear_boxes()


def show_chart():
    if not expenses:
        messagebox.showinfo("Chart", "No expenses yet.")
        return
    totals = {}
    for e in expenses:
        name = e["category"].strip().lower()
        totals[name] = totals.get(name, 0) + e["amount"]
    plt.bar(list(totals.keys()), list(totals.values()))
    plt.title("Category-wise Expenses")
    plt.xlabel("Category")
    plt.ylabel("Amount")
    plt.show()


window = tk.Tk()
window.title("Expense Tracker")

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