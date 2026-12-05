import calendar as calendar_module
import hmac
import os
import secrets
from datetime import date, datetime, timedelta
from functools import wraps

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.security import check_password_hash, generate_password_hash

from database import (
    create_table, create_user, get_user_by_email, get_user_by_id,
    get_tasks, add_task, update_task, delete_task,
    mark_task_completed, mark_task_pending, task_exists
)

app = Flask(__name__)
_secret_key = os.environ.get("SECRET_KEY")
if not _secret_key and os.environ.get("DATABASE_URL"):
    raise RuntimeError("SECRET_KEY must be configured when using the production database.")
app.config.update(
    SECRET_KEY=_secret_key or "local-development-key-change-before-deployment",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.environ.get("DATABASE_URL")),
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
    MAX_CONTENT_LENGTH=16 * 1024,
)
limiter = Limiter(key_func=get_remote_address, app=app, default_limits=[],
                  storage_uri="memory://", strategy="fixed-window")
create_table()

PRIORITIES = ["Low", "Medium", "High"]
CATEGORIES = ["Programming", "University", "AI", "Personal", "Other"]


@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")
    g.user = get_user_by_id(user_id) if user_id is not None else None
    if user_id is not None and g.user is None:
        session.clear()


@app.before_request
def protect_post_requests():
    if request.method == "POST":
        expected = session.get("_csrf_token")
        supplied = request.form.get("_csrf_token", "")
        if not expected or not supplied or not hmac.compare_digest(expected, supplied):
            abort(400, description="Invalid or missing CSRF token.")


@app.context_processor
def inject_csrf_token():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_urlsafe(32)
    return {"csrf_token": session["_csrf_token"], "current_user": getattr(g, "user", None)}


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Content-Security-Policy",
        "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline'; form-action 'self'; base-uri 'self'; frame-ancestors 'none'")
    if request.is_secure or os.environ.get("DATABASE_URL"):
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    response.headers.setdefault("Cache-Control", "no-store")
    return response


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please sign in to access your tasks.", "error")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def safe_next_url(target):
    # Only allow local relative paths to prevent open redirects.
    return target.startswith("/") and not target.startswith("//") and "\\" not in target


def validated_task_form():
    task = request.form.get("task", "").strip()
    due_date = request.form.get("due_date", "").strip()
    priority = request.form.get("priority", "Medium").strip()
    category = request.form.get("category", "Other").strip()
    if not task:
        return None, "Task description is required."
    if len(task) > 500:
        return None, "Task description must be 500 characters or fewer."
    if priority not in PRIORITIES:
        return None, "Please choose a valid priority."
    if category not in CATEGORIES:
        return None, "Please choose a valid category."
    if due_date:
        try:
            parsed_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        except ValueError:
            return None, "Invalid due date. Use YYYY-MM-DD."
        if parsed_date < date.today():
            return None, "Due date cannot be in the past."
    return (task, due_date or None, priority, category), None


@app.context_processor
def inject_navigation():
    pages = [
        ("Dashboard", "home"), ("Manage Tasks", "manage_tasks"),
        ("Progress", "progress_dashboard"), ("Categories", "category_overview"),
        ("Calendar", "calendar_view"),
    ]
    if getattr(g, "user", None):
        pages.append(("Logout", "logout"))
    return {"navigation_pages": pages}


@app.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def register():
    if g.user is not None:
        return redirect(url_for("home"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if len(email) > 254 or "@" not in email or email.startswith("@") or email.endswith("@"):
            flash("Enter a valid email address.", "error")
        elif len(password) < 10:
            flash("Password must contain at least 10 characters.", "error")
        elif len(password) > 128:
            flash("Password is too long.", "error")
        elif password != confirm:
            flash("Passwords do not match.", "error")
        elif get_user_by_email(email):
            flash("An account with this email already exists.", "error")
        else:
            try:
                create_user(email, generate_password_hash(password, method="scrypt"))
                flash("Account created successfully. Please sign in.", "success")
                return redirect(url_for("login"))
            except Exception:
                app.logger.exception("Account registration failed")
                flash("Could not create the account. Please try again.", "error")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    if g.user is not None:
        return redirect(url_for("home"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_user_by_email(email)
        if user is None or not check_password_hash(user[2], password):
            flash("Invalid email or password.", "error")
        else:
            session.clear()
            session["user_id"] = user[0]
            session.permanent = True
            session["_csrf_token"] = secrets.token_urlsafe(32)
            target = request.args.get("next", "")
            return redirect(target if safe_next_url(target) else url_for("home"))
    return render_template("login.html")


@app.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    if request.method == "POST":
        session.clear()
        flash("You have been signed out.", "success")
        return redirect(url_for("login"))
    return render_template("logout.html")


@app.route("/")
@login_required
def home():
    tasks = get_tasks(g.user[0])
    return render_template("index.html", tasks=tasks, priorities=PRIORITIES, categories=CATEGORIES)


@app.route("/manage")
@login_required
def manage_tasks():
    tasks = get_tasks(g.user[0])
    return render_template("manage.html", tasks=tasks, priorities=PRIORITIES, categories=CATEGORIES)


@app.route("/progress")
@login_required
def progress_dashboard():
    tasks = get_tasks(g.user[0])
    completed_tasks = [task for task in tasks if task[2] == 1]
    pending_tasks = [task for task in tasks if task[2] == 0]
    total = len(tasks)
    completion_rate = round(len(completed_tasks) / total * 100) if total else 0
    return render_template("progress.html", tasks=tasks, completed_tasks=completed_tasks,
                           pending_tasks=pending_tasks, completion_rate=completion_rate)


@app.route("/categories")
@login_required
def category_overview():
    tasks = get_tasks(g.user[0])
    category_names = CATEGORIES + sorted({task[5] for task in tasks if task[5] and task[5] not in CATEGORIES})
    category_counts = {name: sum(1 for task in tasks if task[5] == name) for name in category_names}
    priority_counts = {name: sum(1 for task in tasks if task[4] == name) for name in PRIORITIES}
    return render_template("categories.html", tasks=tasks, category_names=category_names,
                           category_counts=category_counts, priority_names=PRIORITIES,
                           priority_counts=priority_counts, total=len(tasks))


@app.route("/calendar")
@login_required
def calendar_view():
    tasks = get_tasks(g.user[0])
    dated_tasks = [task for task in tasks if task[3]]
    today = date.today()
    month_weeks = calendar_module.monthcalendar(today.year, today.month)
    return render_template("calendar.html", tasks=tasks, dated_tasks=dated_tasks,
                           calendar_year=today.year, calendar_month=today.month,
                           calendar_month_name=today.strftime("%B"), month_weeks=month_weeks)


@app.route("/add", methods=["POST"])
@login_required
@limiter.limit("10 per minute")
def add():
    values, error = validated_task_form()
    if error:
        flash(error, "error")
        return redirect(url_for("home"))
    add_task(*values, user_id=g.user[0])
    flash("Task added successfully.", "success")
    return redirect(url_for("home"))


@app.route("/update/<int:task_id>", methods=["POST"])
@login_required
@limiter.limit("20 per minute")
def update(task_id):
    if not task_exists(task_id, g.user[0]):
        abort(404)
    values, error = validated_task_form()
    if error:
        flash(error, "error")
        return redirect(url_for("manage_tasks"))
    task, due_date, priority, category = values
    update_task(task_id, task, priority, category, due_date=due_date,
                update_due_date=True, user_id=g.user[0])
    flash("Task updated successfully.", "success")
    return redirect(url_for("manage_tasks"))


@app.route("/delete/<int:task_id>", methods=["POST"])
@login_required
@limiter.limit("10 per minute")
def delete(task_id):
    if not task_exists(task_id, g.user[0]):
        abort(404)
    delete_task(task_id, g.user[0])
    flash("Task deleted successfully.", "success")
    return redirect(request.referrer if safe_next_url(request.referrer or "") else url_for("home"))


@app.route("/complete/<int:task_id>", methods=["POST"])
@login_required
@limiter.limit("30 per minute")
def complete(task_id):
    if not task_exists(task_id, g.user[0]):
        abort(404)
    mark_task_completed(task_id, g.user[0])
    flash("Task marked as completed.", "success")
    return redirect(request.referrer if safe_next_url(request.referrer or "") else url_for("home"))


@app.route("/reopen/<int:task_id>", methods=["POST"])
@login_required
@limiter.limit("30 per minute")
def reopen(task_id):
    if not task_exists(task_id, g.user[0]):
        abort(404)
    mark_task_pending(task_id, g.user[0])
    flash("Task moved back to pending.", "success")
    return redirect(request.referrer if safe_next_url(request.referrer or "") else url_for("home"))


if __name__ == "__main__":
    app.run()
