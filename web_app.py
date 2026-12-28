import sqlite3
from datetime import date
import secrets
from flask import Flask, request, redirect, render_template_string, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

USERNAME = "admin"
PASSWORD_HASH = generate_password_hash("123")   # tumcha password theva
DB = "expenses.db"


def run(query, values=()):
    db = sqlite3.connect(DB)
    rows = db.execute(query, values).fetchall()
    db.commit()
    db.close()
    return rows


run("""CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT, category TEXT, amount REAL, note TEXT)""")

# common design and menu for all pages
BASE = """
<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Expense Tracker</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; min-height: 100vh;
         color: #f1f5f9; background: linear-gradient(135deg, #0f172a, #312e81, #6d28d9); }
  nav { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px;
        padding: 15px; background: rgba(0,0,0,0.3); }
  nav a { color: white; text-decoration: none; padding: 8px 16px; border-radius: 8px; }
  nav a:hover { background: #8b5cf6; }
  .wrap { max-width: 850px; margin: auto; padding: 20px 15px; }
  .panel { background: rgba(255,255,255,0.1); border-radius: 16px; padding: 20px;
           margin-bottom: 20px; overflow-x: auto; }
  .big { font-size: 32px; color: #6ee7b7; }
  input { display: block; width: 100%; padding: 12px; margin-bottom: 12px;
          border: none; border-radius: 8px; }
  button { padding: 10px 16px; border: none; border-radius: 8px; color: white;
           cursor: pointer; background: #ec4899; }
  table { width: 100%; border-collapse: collapse; }
  th, td { padding: 12px; text-align: left; border-bottom: 1px solid rgba(255,255,255,0.15); }
  .bar { height: 18px; background: #6ee7b7; border-radius: 9px; margin: 5px 0 15px; }
</style>

<nav>
  <a href="/">🏠 Home</a>
  <a href="/add">➕ Add Expense</a>
  <a href="/expenses">📋 All Expenses</a>
  <a href="/summary">📊 Summary</a>
  <a href="/about">ℹ️ About</a>
  <a href="/logout">🚪 Logout</a>
</nav>
<div class="wrap">CONTENT</div>
"""


def page(content, **data):
    return render_template_string(BASE.replace("CONTENT", content), **data)


@app.route("/")
def home():
    count, total = run("SELECT COUNT(*), COALESCE(SUM(amount), 0) FROM expenses")[0]
    return page("""
        <h1>Welcome to My Expense Tracker</h1>
        <div class="panel">Total Spent<div class="big">₹ {{ "%.2f"|format(total) }}</div></div>
        <div class="panel">Total Entries<div class="big">{{ count }}</div></div>
    """, total=total, count=count)


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        run("INSERT INTO expenses (date, category, amount, note) VALUES (?, ?, ?, ?)",
            (str(date.today()), request.form["category"],
             float(request.form["amount"]), request.form["note"]))
        return redirect("/expenses")
    return page("""
        <h1>Add Expense</h1>
        <form class="panel" method="post">
          <input name="category" placeholder="Category" required>
          <input name="amount" type="number" step="0.01" min="0.01" placeholder="Amount" required>
          <input name="note" placeholder="Note">
          <button>Save</button>
        </form>
    """)


@app.route("/expenses")
def expenses():
    search = request.args.get("q", "").strip()
    rows = run("SELECT id, date, category, amount, note FROM expenses "
               "WHERE category LIKE ? OR note LIKE ? ORDER BY id DESC",
               (f"%{search}%", f"%{search}%"))
    total = sum(row[3] for row in rows)
    return page("""
        <h1>All Expenses</h1>
        <form class="panel" method="get">
          <input name="q" value="{{ search }}" placeholder="Search by category or note">
          <button>🔍 Search</button>
          <a href="/expenses" style="color: white; margin-left: 10px">Clear</a>
        </form>
        <div class="panel">
          <table>
            <tr><th>Date</th><th>Category</th><th>Amount</th><th>Note</th><th>Action</th></tr>
            {% for id, day, category, amount, note in rows %}
            <tr>
              <td>{{ day }}</td><td>{{ category }}</td>
              <td>₹ {{ "%.2f"|format(amount) }}</td><td>{{ note }}</td>
              <td>
                <a href="/edit/{{ id }}" style="color: #6ee7b7">✏️ Edit</a>
                <form method="post" action="/delete/{{ id }}"
                      onsubmit="return confirm('Delete this expense?')">
                  <button>Delete</button>
                </form>
              </td>
            </tr>
            {% else %}
            <tr><td colspan="5">No expenses found.</td></tr>
            {% endfor %}
          </table>
          <h3>Total: ₹ {{ "%.2f"|format(total) }}</h3>
        </div>
    """, rows=rows, total=total, search=search)
    

@app.route("/summary")
def summary():
    rows = run("SELECT lower(trim(category)), SUM(amount) FROM expenses "
               "GROUP BY lower(trim(category)) ORDER BY SUM(amount) DESC")
    highest = rows[0][1] if rows else 0
    return page("""
        <h1>Category Summary</h1>
        <div class="panel">
          {% for name, amount in rows %}
            <div>{{ name|title }}: ₹ {{ "%.2f"|format(amount) }}</div>
            <div class="bar" style="width: {{ amount / highest * 100 }}%"></div>
          {% else %}
            No expenses yet.
          {% endfor %}
        </div>
    """, rows=rows, highest=highest)
    
@app.route("/about")
def about():
    return page("""
        <h1>About</h1>
        <div class="panel">This project is made by me using Python and Flask.</div>
    """)

@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit(expense_id):
    if request.method == "POST":
        run("UPDATE expenses SET category = ?, amount = ?, note = ? WHERE id = ?",
            (request.form["category"], float(request.form["amount"]),
             request.form["note"], expense_id))
        return redirect("/expenses")

    rows = run("SELECT category, amount, note FROM expenses WHERE id = ?", (expense_id,))
    if not rows:
        return redirect("/expenses")
    category, amount, note = rows[0]
    return page("""
        <h1>Edit Expense</h1>
        <form class="panel" method="post">
          <input name="category" value="{{ category }}" required>
          <input name="amount" type="number" step="0.01" min="0.01" value="{{ amount }}" required>
          <input name="note" value="{{ note }}">
          <button>Update</button>
        </form>
    """, category=category, amount=amount, note=note)

@app.before_request
def check_login():
    if request.endpoint != "login" and not session.get("logged_in"):
        return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        if (request.form["username"] == USERNAME and
                check_password_hash(PASSWORD_HASH, request.form["password"])):
            session["logged_in"] = True
            return redirect("/")
        error = "Wrong username or password."
    return page("""
        <h1>Login</h1>
        <form class="panel" method="post">
          <input name="username" placeholder="Username" required>
          <input name="password" type="password" placeholder="Password" required>
          <button>Login</button>
          <p>{{ error }}</p>
        </form>
    """, error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run()