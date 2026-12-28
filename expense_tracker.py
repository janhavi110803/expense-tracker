import csv
import os
from datetime import date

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


def show():
    if not expenses:
        print("No expenses yet.")
        return
    total = 0
    for number, e in enumerate(expenses, start=1):
        print(number, e["date"], e["category"], e["amount"], e["note"])
        total += e["amount"]
    print("Total:", total)


def category_total():
    if not expenses:
        print("No expenses yet.")
        return
    totals = {}
    for e in expenses:
        name = e["category"].strip().lower()
        totals[name] = totals.get(name, 0) + e["amount"]
    print("\nCategory-wise total:")
    for name, amount in totals.items():
        print(name, ":", amount)


def monthly_total():
    if not expenses:
        print("No expenses yet.")
        return
    totals = {}
    for e in expenses:
        month = e["date"][:7]
        totals[month] = totals.get(month, 0) + e["amount"]
    print("\nMonthly total:")
    for month, amount in sorted(totals.items()):
        print(month, ":", amount)


while True:
    print("\n--- Expense Tracker ---")
    print("1. Add expense")
    print("2. View expenses")
    print("3. Delete expense")
    print("4. Category-wise total")
    print("5. Monthly total")
    print("6. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        category = input("Category: ")
        try:
            amount = float(input("Amount: "))
        except ValueError:
            print("Please enter a number for the amount.")
            continue
        note = input("Note: ")
        expenses.append({"date": str(date.today()), "category": category,
                         "amount": amount, "note": note})
        save()
        print("Expense added!")

    elif choice == "2":
        show()

    elif choice == "3":
        show()
        if expenses:
            try:
                number = int(input("Enter the number to delete: "))
            except ValueError:
                print("Please enter a valid number.")
                continue
            if 1 <= number <= len(expenses):
                removed = expenses.pop(number - 1)
                save()
                print("Deleted:", removed["category"], removed["amount"])
            else:
                print("That number is not in the list.")

    elif choice == "4":
        category_total()

    elif choice == "5":
        monthly_total()

    elif choice == "6":
        print("Goodbye!")
        break

    else:
        print("Invalid choice, try again.")