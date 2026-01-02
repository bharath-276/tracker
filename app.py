from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

app = Flask(__name__)
app.secret_key = "supersecretkey"  # change in production

# Database connection
def get_db():
    return sqlite3.connect("tasks.db")

# ------------------- LOGIN / REGISTER -------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        try:
            db = get_db()
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            db.commit()
            db.close()
            return redirect("/login")
        except sqlite3.IntegrityError:
            return "Username already exists"

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect("/")
        else:
            return "Invalid credentials"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ------------------- TASK MANAGEMENT -------------------

@app.route("/", methods=["GET", "POST"])
def index():
    if "user_id" not in session:
        return redirect("/login")

    selected_date = (
        request.args.get("date")
        or request.form.get("date")
        or date.today().isoformat()
    )

    user_id = session["user_id"]

    db = get_db()

    tasks = db.execute(
        "SELECT * FROM tasks WHERE user_id = ? AND task_date = ?",
        (user_id, selected_date)
    ).fetchall()

    completed = sum(1 for task in tasks if task[3] == 1)
    total = len(tasks)
    progress = int((completed / total) * 100) if total > 0 else 0

    db.close()

    return render_template(
        "index.html",
        tasks=tasks,
        selected_date=selected_date,
        progress=progress,
        username=session["username"]
    )


@app.route("/add", methods=["POST"])
def add_task():
    if "user_id" not in session:
        return redirect("/login")

    task_name = request.form["task"]
    task_date = request.form["date"]
    category = request.form["category"]
    user_id = session["user_id"]

    db = get_db()
    db.execute(
        "INSERT INTO tasks (name, task_date, done, category, user_id) VALUES (?, ?, ?, ?, ?)",
        (task_name, task_date, 0, category, user_id)
    )
    db.commit()
    db.close()

    return redirect(f"/?date={task_date}")


@app.route("/complete/<int:task_id>")
def complete_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    date_param = request.args.get("date")
    db = get_db()
    db.execute(
        "UPDATE tasks SET done = 1 WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"])
    )
    db.commit()
    db.close()
    return redirect(f"/?date={date_param}")


@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    if "user_id" not in session:
        return redirect("/login")

    date_param = request.args.get("date")
    db = get_db()
    db.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"])
    )
    db.commit()
    db.close()
    return redirect(f"/?date={date_param}")


# ------------------- RUN APP -------------------

if __name__ == "__main__":
    app.run(debug=True)
