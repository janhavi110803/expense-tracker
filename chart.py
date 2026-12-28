import csv
import os
import matplotlib.pyplot as plt

FILE = "expenses.csv"

totals = {}
if os.path.exists(FILE):
    with open(FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            name = row["category"].strip().lower()
            totals[name] = totals.get(name, 0) + float(row["amount"])

if not totals:
    print("No expenses yet.")
else:
    plt.bar(list(totals.keys()), list(totals.values()))
    plt.title("Category-wise Expenses")
    plt.xlabel("Category")
    plt.ylabel("Amount")
    plt.show()